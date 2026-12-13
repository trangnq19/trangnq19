"""Check that the tests can fail: break the model on purpose and expect a named test to catch it.

    python product-datamart/mutation_check.py

A test suite that always passes proves little. Each mutation below re-introduces
one of the traps the model is built around, in a temporary copy.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent

MUTATIONS = [
    # (what breaks, file, original text, replacement, test expected to fail)
    ("keep placeholder ids",
     "model/core/03_txn_fact.sql", "NULLIF(l.person_id, '0') ", "l.person_id ",
     "no_placeholder_person"),
    ("read the person from user_id only",
     "model/core/03_txn_fact.sql",
     "CASE WHEN txn_type = 'deposit_bank' THEN bank_payer_id ELSE user_id END AS person_id",
     "user_id AS person_id",
     "bank_deposits_have_person"),
    ("keep split parents",
     "model/core/03_txn_fact.sql", "WHERE txn_type <> 'split_parent'", "WHERE TRUE",
     "amount_reconciles_to_raw"),
    ("filter status the way it works today",
     "model/derived/01_user_month.sql", "AND counts_for_activity", "AND status = 'success'",
     "kpi_matches_direct_count"),
    ("mislabel retained users",
     "model/derived/02_lifecycle.sql",
     "WHEN is_active AND was_active          THEN 'retained'",
     "WHEN is_active AND was_active          THEN 'resurrected'",
     "churn_matches_previous_month"),
]


def main():
    missed = 0
    for what, rel, old, new, expected in MUTATIONS:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "datamart"
            shutil.copytree(HERE, work, ignore=shutil.ignore_patterns("__pycache__"))
            target = work / rel
            text = target.read_text()
            if old not in text:
                raise SystemExit(f"mutation target not found in {rel}: {old!r}")
            target.write_text(text.replace(old, new))
            out = subprocess.run([sys.executable, str(work / "run.py")],
                                 capture_output=True, text=True).stdout
        failed = [line.split()[1] for line in out.splitlines() if line.strip().startswith("FAIL")]
        caught = expected in failed
        missed += not caught
        print(f"  {'caught' if caught else 'MISSED'}  {what:<40} -> {', '.join(failed) or 'no test failed'}")
    sys.exit(1 if missed else 0)


if __name__ == "__main__":
    main()
