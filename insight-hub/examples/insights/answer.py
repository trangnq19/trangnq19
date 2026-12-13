"""One question, both answers: the number from the metric layer, the reason from the insight store.

    python insight-hub/examples/insights/answer.py

This is what the app and the assistant tools do behind one question. The number
comes from the same compiled definition every other surface uses; the insights
are matched on the same metric and dimension keys.
"""
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "product-datamart"))
sys.path.insert(0, str(ROOT / "product-datamart" / "semantic"))
sys.path.insert(0, str(Path(__file__).parent))
from run import build                                   # noqa: E402
from semantic import METRICS, get_metric                # noqa: E402
from search import find                                 # noqa: E402


def answer(con, question, metric=None, by=None, value=None, start="2025-05-01", end="2025-06-30"):
    print(f"Q: {question}")
    dims = {by: value} if by else {}
    if metric:
        rows = get_metric(con, metric, start, end, by=[by] if by else [])
        rows = [r for r in rows if not by or r[by] == value]
        series = ", ".join(f"{str(r['month'])[:7]}: {r[metric]:,}" for r in rows)
        scope = f" ({by} = {value})" if by else ""
        print(f"   WHAT  {METRICS[metric]['label']}{scope}  {series}")
    hits, weak = find(question, metric, dims)
    for h in hits:
        print(f"   WHY   [{h['match']}] {h['statement']}")
        if h.get("quote"):
            print(f"         “{h['quote']}”")
        print(f"         source: {h['source_ref']} · confidence: {h['confidence']} · evidence: {h['evidence']}")
    if weak:
        print("   NOTE  no strong match in the insight store; treat any finding above as a lead, not an explanation")
    print()


def main():
    con = duckdb.connect()
    build(con, verbose=False)
    answer(con, "Why are bank top-up users less active?", metric="active_users", by="rail", value="bank")
    answer(con, "Why do new users not come back?", metric="new_users")
    answer(con, "What do people say about recurring bills?")
    answer(con, "Why did refunds increase?")


if __name__ == "__main__":
    main()
