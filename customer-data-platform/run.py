"""Build the CDP model for two snapshot dates in DuckDB, test it, and print the daily upsert.

    pip install duckdb pyyaml
    python customer-data-platform/run.py

Each .sql file becomes a table named after the file (without its number prefix).
Each test returns the rows that break a rule; an empty result is a pass.
"""
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import duckdb
import yaml

MODEL = Path(__file__).parent / "model"
AS_OF = date(2025, 5, 31)


def table_name(path):
    return re.sub(r"^\d+_", "", path.stem)


def build_core(con, model=MODEL):
    raw = MODEL / "raw"
    if not (raw / "raw_order_log.csv").exists():
        subprocess.run([sys.executable, str(raw / "make_raw.py")], check=True)
    for csv in sorted(raw.glob("*.csv")):
        con.execute(f"CREATE TABLE {csv.stem} AS SELECT * FROM read_csv_auto('{csv.as_posix()}', all_varchar=false)")
    for f in sorted((model / "core").glob("*.sql")):
        con.execute(f"CREATE OR REPLACE TABLE {table_name(f)} AS {f.read_text()}")


def build_profile(con, as_of, name, model=MODEL):
    con.execute("CREATE OR REPLACE TABLE snapshot AS SELECT ?::DATE AS as_of", [as_of])
    sql = (model / "attributes" / "01_user_profile.sql").read_text()
    con.execute(f"CREATE OR REPLACE TABLE {name} AS {sql}")


def check_registry(con):
    registry = [a["name"] for a in yaml.safe_load((MODEL / "attributes.yaml").read_text())["attributes"]]
    columns = [r[0] for r in con.execute("DESCRIBE user_profile").fetchall()]
    missing = [c for c in columns if c not in registry]
    extra = [c for c in registry if c not in columns]
    ok = not missing and not extra and columns == registry
    print(f"  {'pass' if ok else 'FAIL'}  attribute_registry_matches_table"
          + ("" if ok else f"  (not in registry: {missing}, not in table: {extra})"))
    return ok


def build(con, model=MODEL):
    """Build core, two daily snapshots of the profile, and the upsert between them."""
    build_core(con, model)
    build_profile(con, AS_OF - timedelta(days=1), "user_profile_prev", model)
    build_profile(con, AS_OF, "user_profile", model)
    for f in sorted((model / "serving").glob("*.sql")):
        con.execute(f"CREATE OR REPLACE TABLE {table_name(f)} AS {f.read_text()}")


def failing_tests(con, model=MODEL):
    """Return {test name: number of bad rows} for every test that fails."""
    return {f.stem: len(bad) for f in sorted((model / "tests").glob("*.sql"))
            if (bad := con.execute(f.read_text()).fetchall())}


def main():
    con = duckdb.connect()
    build(con)

    n = con.execute("SELECT COUNT(*) FROM user_profile").fetchone()[0]
    print(f"  user_profile on {AS_OF}: {n:,} profiles\n")

    failed = not check_registry(con)
    for f in sorted((MODEL / "tests").glob("*.sql")):
        bad = con.execute(f.read_text()).fetchall()
        failed += bool(bad)
        print(f"  {'FAIL' if bad else 'pass'}  {f.stem}" + (f"  ({len(bad)} rows, e.g. {bad[0]})" if bad else ""))

    print("\nprofiles by lifecycle stage")
    for stage, k in con.execute("SELECT lifecycle_stage, COUNT(*) FROM user_profile GROUP BY 1 ORDER BY 2 DESC").fetchall():
        print(f"  {stage:<18} {k:>6,}")

    print("\ndaily upsert to the engagement platform")
    for action, k in con.execute("SELECT action, COUNT(*) FROM insider_upsert GROUP BY 1 ORDER BY 1").fetchall():
        print(f"  {action:<18} {k:>6,}")
    print(f"  {'unchanged, not sent':<18} {n - con.execute('SELECT COUNT(*) FROM insider_upsert').fetchone()[0]:>6,}")

    print("\nsegments the journeys start from")
    for f in sorted((MODEL / "segments").glob("*.sql")):
        k = con.execute(f"SELECT COUNT(*) FROM ({f.read_text()})").fetchone()[0]
        print(f"  {f.stem:<22} {k:>6,}")

    naive = con.execute("""
        SELECT COUNT(*), SUM(CAST(gsv AS BIGINT)) FROM raw_order_log
        WHERE CAST(created_at AS TIMESTAMP) >= TIMESTAMP '2025-05-02'
    """).fetchone()
    model = con.execute("SELECT SUM(order_count_30d), SUM(gsv_30d) FROM user_profile").fetchone()
    print("\norders in the last 30 days: naive query on the raw log vs the profile")
    print(f"  {'':<8}{'orders':>10}{'gsv':>16}")
    print(f"  {'naive':<8}{naive[0]:>10,}{naive[1]:>16,}   <- status rows, cancelled orders and rows after the snapshot")
    print(f"  {'model':<8}{model[0]:>10,}{model[1]:>16,}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
