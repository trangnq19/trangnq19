"""Answer a pivot from a pre-computed cube. Look up, never estimate, never add distinct counts.

A pivot is Rows × Header with one Value and some Filters. The engine needs the combination
S = rows ∪ header ∪ filter dimensions and decides, per value:

1. |S| > k                                    -> no number (outside what was pre-computed)
2. a combination equal to S exists            -> read it
3. none equal, value additive, a finer one    -> add up the finer cells
4. none equal, value distinct                 -> no number
5. "is not" filter, or several "is" values, on a distinct value -> no number,
   because the users of A ∪ B cannot be rebuilt from A and B

Totals of a distinct value are read from the coarser combination (the same pivot without the
dimension being totalled), never summed from the rows.
"""
from itertools import product

NULL = "∅"


class NoNumber(Exception):
    pass


def _find(cube, dims):
    want = sorted(cube["dims"].index(d) for d in dims)
    for s in cube["sets"]:
        if sorted(s["dims"]) == want:
            return s
    return None


def _decode(cube, s, row):
    return {cube["dims"][i]: cube["dimValues"][cube["dims"][i]][row[j]] for j, i in enumerate(s["dims"])}


def _value(cube, s, row, value_id):
    return row[len(s["dims"]) + cube["values"].index(value_id)]


def _filters_ok(coords, filters):
    for f in filters:
        v = coords[f["dim"]]
        if f["op"] == "is" and v not in f["values"]:
            return False
        if f["op"] == "is_not" and v in f["values"]:
            return False
    return True


def cells(cube, value_id, by, filters=()):
    """Return {tuple of values of `by`: number} for one value, or raise NoNumber with the reason."""
    kind = cube["additive"].get(value_id)
    if kind is None:
        raise NoNumber("value not in this cube")
    distinct = kind is False
    if distinct and any(f["op"] == "is_not" or len(f["values"]) > 1 for f in filters):
        raise NoNumber("distinct count cannot be split by an exclusion or a multi-value filter")
    needed = sorted(set(by) | {f["dim"] for f in filters})
    if any(d not in cube["dims"] for d in needed):
        raise NoNumber("dimension not in this cube")
    if len(needed) > cube["k"]:
        raise NoNumber(f"{len(needed)} dimensions, cube pre-computes up to {cube['k']}")

    s = _find(cube, needed)
    if s is None:
        if distinct:
            raise NoNumber("no exact combination and a distinct count cannot be rolled up")
        finer = [x for x in cube["sets"] if set(needed) <= {cube["dims"][i] for i in x["dims"]}]
        if not finer:
            raise NoNumber("no combination contains these dimensions")
        s = min(finer, key=lambda x: len(x["dims"]))

    out = {}
    for row in s["rows"]:
        coords = _decode(cube, s, row)
        if not _filters_ok(coords, filters):
            continue
        key = tuple(coords[d] for d in by)
        v = _value(cube, s, row, value_id)
        if kind == "parts":
            acc = out.setdefault(key, [0, 0])
            acc[0] += v[0]
            acc[1] += v[1]
        else:
            out[key] = out.get(key, 0) + v
    if kind == "parts":
        out = {k: (a / c if c else None) for k, (a, c) in out.items()}
    return out


def pivot(cube, value_id, rows=(), header=(), filters=()):
    """A full pivot with row totals, column totals and a grand total. Missing cells are None."""
    rows, header = list(rows), list(header)
    try:
        body = cells(cube, value_id, rows + header, filters)
    except NoNumber as e:
        return {"ok": False, "reason": str(e)}

    def total(dims):
        try:
            return cells(cube, value_id, dims, filters)
        except NoNumber:
            return None

    return {
        "ok": True,
        "row_keys": sorted({k[:len(rows)] for k in body}),
        "col_keys": sorted({k[len(rows):] for k in body}),
        "body": body,
        "row_totals": total(rows) if header else None,
        "col_totals": total(header) if rows else None,
        "grand_total": (total([]) or {}).get(()),
    }


def naive_sum(cube, value_id, dim):
    """What a tool that adds up rows would show as the total."""
    return sum(cells(cube, value_id, [dim]).values())


def format_pivot(cube, p, value_id, rows, header):
    if not p["ok"]:
        return f"  No number: {p['reason']}"
    fmt = lambda v: "—" if v is None else (f"{v:,.0f}" if isinstance(v, (int, float)) else str(v))
    cols = p["col_keys"]
    lines = []
    head = " × ".join(rows) or ""
    lines.append("  " + head.ljust(22) + "".join(" / ".join(c).rjust(14) for c in cols) + ("Total".rjust(14) if header else ""))
    for rk in p["row_keys"]:
        vals = [p["body"].get(rk + ck) for ck in cols]
        rt = p["row_totals"].get(rk) if p["row_totals"] else None
        lines.append("  " + " · ".join(rk).ljust(22) + "".join(fmt(v).rjust(14) for v in vals) + (fmt(rt).rjust(14) if header else ""))
    if rows:
        ct = [p["col_totals"].get(ck) if p["col_totals"] else None for ck in cols]
        lines.append("  " + "Total".ljust(22) + "".join(fmt(v).rjust(14) for v in ct) + (fmt(p["grand_total"]).rjust(14) if header else ""))
    return "\n".join(lines)
