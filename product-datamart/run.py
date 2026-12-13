"""Build the model raw -> core -> derived -> serving in DuckDB and run its tests.

    pip install duckdb
    python product-datamart/run.py

Each .sql file becomes a table named after the file (without its number prefix).
Each test returns the rows that break a rule; an empty result is a pass.
"""
import re
import subprocess
import sys
from pathlib import Path

import duckdb

MODEL = Path(__file__).parent / "model"
LAYERS = ["core", "derived", "serving"]


def table_name(path):
    return re.sub(r"^\d+_", "", path.stem)


def build(con, verbose=True):
    """Load the synthetic raw tables and build every layer into the connection."""
    raw = MODEL / "raw"
    if not (raw / "raw_ledger.csv").exists():
        subprocess.run([sys.executable, str(raw / "make_raw.py")], check=True)

    for csv in sorted(raw.glob("*.csv")):
        con.execute(f"CREATE TABLE {csv.stem} AS SELECT * FROM read_csv_auto('{csv.as_posix()}')")

    for layer in LAYERS:
        for f in sorted((MODEL / layer).glob("*.sql")):
            name = table_name(f)
            con.execute(f"CREATE OR REPLACE TABLE {name} AS {f.read_text()}")
            n = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            if verbose:
                print(f"  built {layer}/{name:<16} {n:>7,} rows")


def main():
    con = duckdb.connect()
    build(con)

    failed = 0
    print()
    for f in sorted((MODEL / "tests").glob("*.sql")):
        bad = con.execute(f.read_text()).fetchall()
        failed += bool(bad)
        print(f"  {'FAIL' if bad else 'pass'}  {f.stem}" + (f"  ({len(bad)} rows, e.g. {bad[0]})" if bad else ""))

    cur = con.execute("SELECT * FROM kpi_monthly")
    cols = [c[0] for c in cur.description]
    print("\nkpi_monthly")
    print("  " + "  ".join(f"{c:>17}" for c in cols))
    for r in cur.fetchall():
        print("  " + "  ".join(f"{v:%Y-%m}".rjust(17) if hasattr(v, "year") else f"{v:>17,}" for v in r))

    naive = con.execute("""
        SELECT DATE_TRUNC('month', CAST(created_at AS DATE)) AS month,
               COUNT(DISTINCT user_id) AS naive_active_users
        FROM raw_ledger
        WHERE status IN ('success', 'refunded') AND user_id IS NOT NULL
        GROUP BY 1 ORDER BY 1
    """).fetchall()
    modeled = dict(con.execute("SELECT month, active_users FROM kpi_monthly").fetchall())
    print("\nnaive query on raw vs modeled table")
    print("  month       naive  modeled")
    naive = dict(naive)
    for month in sorted(modeled):
        print(f"  {month:%Y-%m}  {naive.get(month, 0):>7,}  {modeled[month]:>7,}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
