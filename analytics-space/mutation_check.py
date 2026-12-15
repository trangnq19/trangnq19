"""Break the analytics space on purpose, one mistake at a time, and check that a gate or a rule catches it.

    python analytics-space/mutation_check.py
"""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "engine"))
sys.path.insert(0, str(Path(__file__).parent))

import build_cubes  # noqa: E402
from run import rule_tests  # noqa: E402

ORIGINAL_MEASURE = build_cubes.measure_sql
ORIGINAL_QUERY = build_cubes.cube_query


def forget_distinct(v):
    return [e.replace("COUNT(DISTINCT ", "COUNT(") for e in ORIGINAL_MEASURE(v)]


def drop_null_dimension(spec, src):
    sql, dims, sets = ORIGINAL_QUERY(spec, src)
    if "user_type" in dims:
        sql = sql.replace("GROUP BY GROUPING SETS", "WHERE user_type IS NOT NULL\nGROUP BY GROUPING SETS")
    return sql, dims, sets


def build_quietly():
    with contextlib.redirect_stdout(io.StringIO()):
        return build_cubes.build_all(write=False, verbose=False)


def rejected(name):
    _, failed = build_quietly()
    return name in failed


def main():
    results = []

    build_cubes.measure_sql = forget_distinct
    results.append(("Forget DISTINCT in the cube query", "anchor_totals_match_direct_query", rejected("transaction")))
    build_cubes.measure_sql = ORIGINAL_MEASURE

    build_cubes.cube_query = drop_null_dimension
    results.append(("Drop rows whose dimension is NULL", "anchor_totals + every_dimension_value", rejected("transaction")))
    build_cubes.cube_query = ORIGINAL_QUERY

    cubes, _ = build_quietly()
    cube = cubes["transaction"]
    cube["additive"]["active_users"] = True
    with contextlib.redirect_stdout(io.StringIO()):
        caught = rule_tests(cube) > 0
    results.append(("Mark a distinct count as additive", "lookup rule tests", caught))

    print(f"  {'mutation':<38} {'caught by':<40} result")
    for label, by, caught in results:
        print(f"  {label:<38} {by:<40} {'caught' if caught else 'MISSED'}")
    sys.exit(0 if all(c for _, _, c in results) else 1)


if __name__ == "__main__":
    main()
