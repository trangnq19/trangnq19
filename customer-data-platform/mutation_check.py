"""Break the CDP model on purpose, one trap at a time, and check that a named test fails.

    python customer-data-platform/mutation_check.py

A test suite that always passes proves little. Each mutation below undoes one fix
from the model; the run passes only if the expected test catches it.
"""
import shutil
import sys
import tempfile
from pathlib import Path

import duckdb

from run import MODEL, build, failing_tests

MUTATIONS = [
    ("Count cancelled orders as completed", "core/02_order_fact.sql",
     "arg_max(status, updated_at) = 'completed' AS is_completed", "TRUE AS is_completed",
     "orders_reconcile_to_raw"),
    ("Read orders after the snapshot date", "attributes/01_user_profile.sql",
     "WHERE order_fact.created_at < s.cutoff", "WHERE TRUE",
     "no_future_rows"),
    ("Keep tickets synced twice", "core/03_ticket_fact.sql",
     "SELECT DISTINCT", "SELECT",
     "tickets_counted_once"),
    ("Treat a later sign-up as already known", "attributes/01_user_profile.sql",
     "CASE WHEN x.signup_datetime < s.cutoff THEN x.signup_datetime END", "x.signup_datetime",
     "no_future_rows"),
    ("Send the whole table every day", "serving/01_insider_upsert.sql",
     "WHERE p.device_id IS NULL", "WHERE TRUE OR p.device_id IS NULL",
     "upsert_sends_only_changes"),
]


def main():
    print(f"  {'mutation':<42} {'expected test':<28} result")
    missed = 0
    for label, rel, old, new, expected in MUTATIONS:
        with tempfile.TemporaryDirectory() as tmp:
            model = Path(tmp) / "model"
            shutil.copytree(MODEL, model, ignore=shutil.ignore_patterns("*.csv"))
            target = model / rel
            text = target.read_text()
            assert old in text, f"mutation anchor not found in {rel}: {old}"
            target.write_text(text.replace(old, new))
            con = duckdb.connect()
            build(con, model)
            caught = expected in failing_tests(con, model)
        missed += not caught
        print(f"  {label:<42} {expected:<28} {'caught' if caught else 'MISSED'}")
    sys.exit(1 if missed else 0)


if __name__ == "__main__":
    main()
