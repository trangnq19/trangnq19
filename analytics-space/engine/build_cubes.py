"""Build one pre-aggregated cube per catalog table, in one scan each, and refuse to write a cube that fails a gate.

    python analytics-space/engine/build_cubes.py

For every table in semantic/catalog.yaml:
1. list every combination of 0..k dimensions (itertools.combinations)
2. compute all of them in a single GROUP BY GROUPING SETS query
3. file each output row under its combination using the GROUPING() flags
4. write a compact, index-encoded cube that only stores combinations that have data
5. run five gates first; one failure and the cube is not written
"""
import itertools
import json
import subprocess
import sys
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "semantic" / "catalog.yaml"
OUT = ROOT / "cubes"
NULL = "∅"


def load_catalog(path=CATALOG):
    return yaml.safe_load(Path(path).read_text())["tables"]


def ensure_sample():
    if not (ROOT / "data" / "txn.csv").exists():
        subprocess.run([sys.executable, str(ROOT / "data" / "make_sample.py")], check=True)


def grouping_sets(dims, k):
    return [c for r in range(min(k, len(dims)) + 1) for c in itertools.combinations(dims, r)]


def measure_sql(v):
    f = v["field"]
    if v["agg"] == "distinct":
        return [f"COUNT(DISTINCT {f}) AS {v['id']}"]
    if v["agg"] == "count":
        return [f"COUNT({f}) AS {v['id']}"]
    if v["agg"] == "sum":
        return [f"SUM({f}) AS {v['id']}"]
    if v["agg"] == "avg":
        return [f"SUM({f}) AS {v['id']}__sum", f"COUNT({f}) AS {v['id']}__cnt"]
    raise ValueError(f"unknown aggregation {v['agg']}")


def cube_query(spec, src):
    dims = list(spec["dimensions"])
    sets = grouping_sets(dims, spec["k"])
    sets_sql = ",\n    ".join("(" + ", ".join(s) + ")" for s in sets)
    flags = ", ".join(f"GROUPING({d}) AS g_{d}" for d in dims)
    measures = ",\n  ".join(e for v in spec["values"] for e in measure_sql(v))
    sql = f"""
SELECT {", ".join(dims)}, {flags},
  {measures}
FROM read_csv_auto('{src.as_posix()}', header = true)
GROUP BY GROUPING SETS (
    {sets_sql}
)"""
    return sql, dims, sets


def cell_value(row, v):
    if v["agg"] == "avg":
        return [row[f"{v['id']}__sum"], row[f"{v['id']}__cnt"]]
    return row[v["id"]]


def encode(name, spec, rows, dims):
    values = spec["values"]
    dim_values = {d: sorted({NULL if r[d] is None else str(r[d]) for r in rows if r[f"g_{d}"] == 0}) for d in dims}
    index = {d: {v: i for i, v in enumerate(vals)} for d, vals in dim_values.items()}
    sets = {}
    for r in rows:
        present = tuple(i for i, d in enumerate(dims) if r[f"g_{d}"] == 0)
        coords = [index[dims[i]][NULL if r[dims[i]] is None else str(r[dims[i]])] for i in present]
        sets.setdefault(present, []).append(coords + [cell_value(r, v) for v in values])
    return {
        "table": name,
        "k": spec["k"],
        "dims": dims,
        "dimValues": dim_values,
        "values": [v["id"] for v in values],
        "additive": {v["id"]: v["additive"] for v in values},
        "sets": [{"dims": list(k), "rows": sorted(v)} for k, v in sorted(sets.items(), key=lambda kv: (len(kv[0]), kv[0]))],
    }


def set_rows(cube, dim_names):
    want = sorted(cube["dims"].index(d) for d in dim_names)
    for s in cube["sets"]:
        if sorted(s["dims"]) == want:
            return s["rows"]
    return None


def value_at(cube, row, value_id, n_dims):
    return row[n_dims + cube["values"].index(value_id)]


def independent_totals(con, spec, src):
    out = {}
    for v in spec["values"]:
        f = v["field"]
        base = f"FROM read_csv_auto('{src.as_posix()}', header = true)"
        if v["agg"] == "distinct":
            out[v["id"]] = con.execute(f"SELECT COUNT(*) FROM (SELECT {f} {base} WHERE {f} IS NOT NULL GROUP BY {f})").fetchone()[0]
        elif v["agg"] == "count":
            out[v["id"]] = con.execute(f"SELECT COUNT(*) {base} WHERE {f} IS NOT NULL").fetchone()[0]
        elif v["agg"] == "sum":
            out[v["id"]] = con.execute(f"SELECT COALESCE(SUM({f}), 0) {base}").fetchone()[0]
        else:
            out[v["id"]] = list(con.execute(f"SELECT SUM({f}), COUNT({f}) {base}").fetchone())
    return out


def gates(con, spec, src, cube, expected_sets):
    """Return [(gate, passed, detail)]. Every gate must pass before the cube is written."""
    results = []
    total_row = set_rows(cube, [])[0]
    totals = {v: value_at(cube, total_row, v, 0) for v in cube["values"]}

    anchors = independent_totals(con, spec, src)
    bad = {v: (totals[v], anchors[v]) for v in cube["values"] if totals[v] != anchors[v]}
    results.append(("anchor_totals_match_direct_query", not bad, bad or "every grand total equals a separate query on the source"))

    got = len(cube["sets"])
    results.append(("every_combination_present", got == len(expected_sets), f"{got} of {len(expected_sets)} combinations"))

    wrong, low, overlap = [], [], {}
    for d in cube["dims"]:
        rows = set_rows(cube, [d])
        for v in cube["values"]:
            kind = cube["additive"][v]
            cells = [value_at(cube, r, v, 1) for r in rows]
            if kind == "parts":
                s = [sum(c[0] for c in cells), sum(c[1] for c in cells)]
                if s != list(totals[v]):
                    wrong.append(f"{v} by {d}")
            elif kind:
                if sum(cells) != totals[v]:
                    wrong.append(f"{v} by {d}")
            else:
                s = sum(cells)
                if s < totals[v]:
                    low.append(f"{v} by {d}")
                overlap[(d, v)] = (s, totals[v])
    results.append(("additive_children_equal_total", not wrong, wrong or "sums and (sum, count) parts reconcile on every dimension"))
    results.append(("distinct_children_at_least_total", not low, low or "no group lost: every split of a distinct count covers the total"))

    missing = []
    for d in cube["dims"]:
        raw = {NULL if r[0] is None else str(r[0]) for r in con.execute(
            f"SELECT DISTINCT {d} FROM read_csv_auto('{src.as_posix()}', header = true)").fetchall()}
        if raw != set(cube["dimValues"][d]):
            missing.append(f"{d}: {sorted(raw - set(cube['dimValues'][d]))}")
    results.append(("every_dimension_value_present", not missing, missing or "including real NULLs, kept apart from rolled-up totals"))
    return results, overlap


def build_table(con, name, spec, root=ROOT):
    src = root / spec["source"]
    sql, dims, sets = cube_query(spec, src)
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    cube = encode(name, spec, rows, dims)
    cube["meta"] = {"grouping_sets": len(sets), "rows": len(rows)}
    checks, overlap = gates(con, spec, src, cube, sets)
    return cube, checks, overlap


def build_all(catalog=None, write=True, verbose=True):
    ensure_sample()
    catalog = catalog or load_catalog()
    con = duckdb.connect()
    cubes, failed = {}, []
    OUT.mkdir(exist_ok=True)
    for name, spec in catalog.items():
        cube, checks, overlap = build_table(con, name, spec)
        if verbose:
            m = cube["meta"]
            print(f"\n  {name}: {len(spec['dimensions'])} dimensions, k={spec['k']} -> {m['grouping_sets']} combinations, "
                  f"{m['rows']:,} rows, one scan")
            for gate, ok, detail in checks:
                print(f"    {'pass' if ok else 'FAIL'}  {gate}" + ("" if ok else f"  {detail}"))
        if all(ok for _, ok, _ in checks):
            cubes[name] = cube
            cube["overlap"] = {f"{d}|{v}": list(x) for (d, v), x in overlap.items()}
            if write:
                text = json.dumps(cube, separators=(",", ":"), default=float)
                (OUT / f"{name}.json").write_text(text)
                if verbose:
                    print(f"    wrote cubes/{name}.json ({len(text) / 1024:.0f} KB)")
        else:
            failed.append(name)
            if verbose:
                print(f"    cube rejected, nothing written")
    return cubes, failed


if __name__ == "__main__":
    _, failed = build_all()
    sys.exit(1 if failed else 0)
