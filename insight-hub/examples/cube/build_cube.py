"""Build a K-capped semantic cube in one scan, then self-check it.

    python examples/cube/build_cube.py

Reads examples/data/txn.csv (run make_sample.py first) with DuckDB and writes
examples/cube/cube.json.
"""
import itertools
import json
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
SRC = HERE.parent / "data" / "txn.csv"
OUT = HERE / "cube.json"

DIMENSIONS = ["month", "rail", "segment", "size_bucket", "program"]
K = 3

MEASURES = {
    # name: (SQL expression, additive?)
    "users":     ("COUNT(DISTINCT user_id)",    False),
    "accounts":  ("COUNT(DISTINCT account_id)", False),
    "txn_count": ("COUNT(*)",                   True),
    "amount":    ("SUM(amount)",                True),
}


def grouping_sets(dims, k):
    """Every combination of 0..k dimensions, as tuples."""
    return [c for r in range(k + 1) for c in itertools.combinations(dims, r)]


def build_sql(dims, k):
    sets = grouping_sets(dims, k)
    sets_sql = ",\n    ".join("(" + ", ".join(s) + ")" for s in sets)
    flags = ",\n  ".join(f"GROUPING({d}) AS g_{d}" for d in dims)
    measures = ",\n  ".join(f"{expr} AS {name}" for name, (expr, _) in MEASURES.items())
    return f"""
WITH txn AS (
  SELECT *, strftime(CAST(txn_date AS DATE), '%Y-%m') AS month
  FROM read_csv_auto('{SRC.as_posix()}')
)
SELECT
  {", ".join(dims)},
  {flags},
  {measures}
FROM txn
GROUP BY GROUPING SETS (
    {sets_sql}
)""", sets


def key_of(row, dims):
    """Cube key: the dimensions that are NOT rolled up in this row, sorted."""
    return "|".join(sorted(d for d in dims if row[f"g_{d}"] == 0)) or "__total__"


def rows_to_cube(rows, dims):
    cube = {}
    for r in rows:
        key = key_of(r, dims)
        coords = "|".join(f"{d}={r[d]}" for d in sorted(dims) if r[f"g_{d}"] == 0) or "*"
        cube.setdefault(key, {})[coords] = {m: r[m] for m in MEASURES}
    return cube


def self_check(con, cube, sets, dims):
    errors = []

    expected = {"|".join(sorted(s)) or "__total__" for s in sets}
    missing = expected - set(cube)
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")

    total = cube["__total__"]["*"]
    direct = con.execute(
        f"SELECT COUNT(DISTINCT user_id), SUM(amount) FROM read_csv_auto('{SRC.as_posix()}')"
    ).fetchone()
    if (total["users"], total["amount"]) != direct:
        errors.append(f"grand total {total['users']}, {total['amount']} != direct {direct}")

    for d in dims:
        children = cube[d].values()
        for m, (_, additive) in MEASURES.items():
            s = sum(c[m] for c in children)
            if additive and s != total[m]:
                errors.append(f"{m} by {d} sums to {s}, total is {total[m]}")
            if not additive and s < total[m]:
                errors.append(f"{m} by {d} sums to {s} < total {total[m]}")
    return errors


def main():
    con = duckdb.connect()
    sql, sets = build_sql(DIMENSIONS, K)
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    cube = rows_to_cube(rows, DIMENSIONS)

    errors = self_check(con, cube, sets, DIMENSIONS)
    if errors:
        raise SystemExit("cube rejected:\n  " + "\n  ".join(errors))

    payload = {
        "dimensions": DIMENSIONS,
        "k": K,
        "measures": {m: {"additive": a} for m, (_, a) in MEASURES.items()},
        "cells": cube,
    }
    OUT.write_text(json.dumps(payload, indent=1, default=int))
    total = cube["__total__"]["*"]
    by_month = sum(c["users"] for c in cube["month"].values())
    print(f"{len(sets)} grouping sets, {len(rows)} rows -> {OUT.name}")
    print(f"users: total {total['users']}, sum over months {by_month} "
          f"(overlap {by_month - total['users']} would be double counted)")


if __name__ == "__main__":
    main()
