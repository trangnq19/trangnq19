"""Build the cubes, prove the lookup rules, and answer a few pivots the way the app does.

    pip install duckdb pyyaml
    python analytics-space/run.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "engine"))

from build_cubes import build_all  # noqa: E402
from lookup import NoNumber, cells, format_pivot, naive_sum, pivot  # noqa: E402


def rule_tests(cube):
    """Each rule of the lookup engine, as a test that must hold on the built cube."""
    def raises(fn):
        try:
            fn()
            return False
        except NoNumber:
            return True

    jun = [{"dim": "month", "op": "is", "values": ["2025-06"]}]
    tests = [
        ("exact combination is read as is",
         lambda: cells(cube, "active_users", ["rail"], jun)[("bank",)] > 0),
        ("additive value rolls up from a finer combination",
         lambda: sum(cells(cube, "tpv_in", ["month"]).values()) == cells(cube, "tpv_in", [])[()]),
        ("distinct value is never rolled up across a multi-value filter",
         lambda: raises(lambda: cells(cube, "active_users", [], [{"dim": "month", "op": "is", "values": ["2025-05", "2025-06"]}]))),
        ("additive value may sum a multi-value filter",
         lambda: cells(cube, "tpv_in", [], [{"dim": "month", "op": "is", "values": ["2025-05", "2025-06"]}])[()] > 0),
        ("distinct value with an exclusion filter has no number",
         lambda: raises(lambda: cells(cube, "active_users", ["month"], [{"dim": "status", "op": "is_not", "values": ["failed"]}]))),
        ("more dimensions than k has no number",
         lambda: raises(lambda: cells(cube, "active_users", ["month", "rail", "user_type", "role"]))),
        ("distinct total is read from the coarser combination, not summed",
         lambda: pivot(cube, "active_users", rows=["month"])["grand_total"] == cells(cube, "active_users", [])[()]),
        ("average rolls up from (sum, count), not from averages",
         lambda: avg_rolls_up(cube)),
    ]
    failed = 0
    for name, fn in tests:
        ok = bool(fn())
        failed += not ok
        print(f"    {'pass' if ok else 'FAIL'}  {name}")
    return failed


def avg_rolls_up(cube):
    """Two months merged: the engine must return (s1 + s2) / (c1 + c2), not the mean of two averages."""
    months = ["2025-05", "2025-06"]
    s = next(x for x in cube["sets"] if x["dims"] == [cube["dims"].index("month")])
    vals = cube["dimValues"]["month"]
    parts = [r[1 + cube["values"].index("avg_amount")] for r in s["rows"] if vals[r[0]] in months]
    right = sum(p[0] for p in parts) / sum(p[1] for p in parts)
    wrong = sum(p[0] / p[1] for p in parts) / len(parts)
    got = cells(cube, "avg_amount", [], [{"dim": "month", "op": "is", "values": months}])[()]
    return abs(got - right) < 1e-6 and abs(right - wrong) > 1e-6


def show(cube, title, value, rows=(), header=(), filters=()):
    print(f"\n  {title}")
    print(format_pivot(cube, pivot(cube, value, rows, header, filters), value, list(rows), list(header)))


def main():
    cubes, failed = build_all()
    if failed:
        sys.exit(1)
    tx = cubes["transaction"]

    print("\n  lookup rules")
    failed_rules = rule_tests(tx)

    ok = [{"dim": "status", "op": "is", "values": ["success"]}]
    show(tx, "Rows: Month · Value: Active users", "active_users", rows=["month"])
    show(tx, "Rows: Month · Header: Rail · Value: TPV in", "tpv_in", rows=["month"], header=["rail"])
    show(tx, "Rows: Month · Header: Rail · Filter: Status is success · Value: Active users",
         "active_users", rows=["month"], header=["rail"], filters=ok)
    show(tx, "Rows: Month × User type · Header: Rail · Filter: Status is success · Value: Active users",
         "active_users", rows=["month", "user_type"], header=["rail"], filters=ok)
    show(tx, "Rows: Month · Filter: Status is not failed · Value: Active users",
         "active_users", rows=["month"], filters=[{"dim": "status", "op": "is_not", "values": ["failed"]}])
    print("\n  Rows: Month · Values: Transactions (distinct) next to Transaction rows (count)")
    distinct, raw = cells(tx, "transactions", ["month"]), cells(tx, "txn_rows", ["month"])
    print(f"  {'month':<22}{'transactions':>14}{'rows':>14}")
    for k in sorted(distinct):
        print(f"  {k[0]:<22}{distinct[k]:>14,}{raw[k]:>14,}")
    print(f"  {'Total':<22}{cells(tx, 'transactions', [])[()]:>14,}{cells(tx, 'txn_rows', [])[()]:>14,}"
          "   <- bank top-ups are logged twice")

    print("\n  what adding up rows would show as the total")
    print(f"  {'dimension':<12}{'value':<16}{'sum of rows':>14}{'real total':>14}{'overstated':>12}")
    for dim in ["month", "rail", "role", "status"]:
        for v in ["active_users", "receivers"]:
            s, t = naive_sum(tx, v, dim), cells(tx, v, [])[()]
            print(f"  {dim:<12}{v:<16}{s:>14,}{t:>14,}{s / t:>11.2f}×")

    sys.exit(1 if failed_rules else 0)


if __name__ == "__main__":
    main()
