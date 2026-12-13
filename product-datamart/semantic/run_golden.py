"""Golden checks for the semantic layer. A definition change must keep all of these green.

    python product-datamart/semantic/run_golden.py
"""
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))
from run import build                                    # noqa: E402
from semantic import METRICS, SemanticError, check_sql, compile_metric, get_metric, total  # noqa: E402

START, END = "2025-01-01", "2025-06-30"
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"  {'pass' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))


def main():
    con = duckdb.connect()
    build(con, verbose=False)
    kpi = {r[0]: r for r in con.execute(
        "SELECT month, active_users, new_users, active_accounts, deposit_amount FROM kpi_monthly").fetchall()}

    print("the layer agrees with the serving table")
    for metric, col in [("active_users", 1), ("new_users", 2), ("active_accounts", 3), ("deposit_amount", 4)]:
        got = {str(r["month"])[:7]: r[metric] for r in get_metric(con, metric, START, END)}
        want = {str(m)[:7]: r[col] for m, r in kpi.items()}
        check(metric, got == want, f"{got} != {want}")

    print("additive and non-additive metrics behave differently")
    by_type = get_metric(con, "deposit_amount", "2025-06-01", "2025-06-30", by=["txn_type"])
    check("deposit_amount: parts add up to the total",
          sum(r["deposit_amount"] for r in by_type) == total(con, "deposit_amount", "2025-06-01", "2025-06-30"))
    by_rail = get_metric(con, "active_users", "2025-06-01", "2025-06-30", by=["rail"])
    direct = total(con, "active_users", "2025-06-01", "2025-06-30")
    summed = sum(r["active_users"] for r in by_rail)
    check("active_users: summing rails would overcount, total() does not", summed > direct, f"{summed} vs {direct}")
    try:
        total(con, "active_users", START, END)
        check("active_users: refuses a multi-month total", False)
    except SemanticError:
        check("active_users: refuses a multi-month total", True)
    try:
        compile_metric("new_users", START, END, by=["rail"])
        check("new_users: refuses a dimension its table does not have", False)
    except SemanticError:
        check("new_users: refuses a dimension its table does not have", True)

    print("guardrails reject unsafe SQL")
    bad = {
        "SELECT *": "SELECT * FROM txn_fact WHERE txn_date >= DATE '2025-06-01'",
        "no partition filter": "SELECT COUNT(*) FROM txn_fact",
        "table outside the registry": "SELECT COUNT(*) FROM raw_ledger",
        "not a SELECT": "DELETE FROM txn_fact WHERE txn_date >= DATE '2025-06-01'",
    }
    for name, sql in bad.items():
        check(name, bool(check_sql(sql)))
    check("every compiled metric passes its own guardrails",
          all(not check_sql(compile_metric(m, START, END)) for m in METRICS))

    print(f"\n{sum(results)}/{len(results)} golden checks passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
