"""One question, both kinds of evidence.

    python insight-hub/examples/insights/answer.py

The number comes from the metric layer. The findings come from the insight
store. They meet on the segment name, which both sides take from the datamart.
"""
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "product-datamart"))
sys.path.insert(0, str(ROOT / "product-datamart" / "semantic"))
sys.path.insert(0, str(Path(__file__).parent))
from run import build                                   # noqa: E402
from semantic import DIMS, METRICS, get_metric          # noqa: E402
from search import INSIGHTS, find                       # noqa: E402
from router import route                                # noqa: E402

LABEL = {"analysis": "numbers", "survey": "survey", "interview": "interview"}


def check_vocabulary():
    """Every segment used by an insight must be a dimension the datamart knows."""
    unknown = sorted({i["segment"] for i in INSIGHTS
                      if i["segment"] != "all" and i["segment"].split("=")[0] not in DIMS})
    if unknown:
        raise SystemExit(f"insights use segments the datamart does not have: {unknown}")


def answer(con, question, metric=None, theme=None, segment=None, start="2025-05-01", end="2025-06-30"):
    kind = route(question)
    print(f"Q: {question}\n   ROUTE {kind}")
    if metric and kind in ("number", "trend", "why"):
        by, value = segment.split("=") if segment else (None, None)
        rows = get_metric(con, metric, start, end, by=[by] if by else [])
        rows = [r for r in rows if not by or r[by] == value]
        series = ", ".join(f"{str(r['month'])[:7]}: {r[metric]:,}" for r in rows)
        print(f"   WHAT  {METRICS[metric]['label']}{f' ({segment})' if segment else ''}  {series}")
    if kind in ("why", "concluded"):
        hits, weak = find(question, theme, segment)
        for h in hits:
            print(f"   WHY   [{LABEL[h['source_type']]}] {h['statement']}")
            if h.get("quote"):
                print(f"         “{h['quote']}”")
            print(f"         evidence: {h['evidence']} · source: {h['source_ref']} · confidence: {h['confidence']}")
        if weak:
            print("   NOTE  nothing in the store matches well; say so instead of guessing")
    print()


def main():
    check_vocabulary()
    con = duckdb.connect()
    build(con, verbose=False)
    answer(con, "Why are bank top-up users less active?", metric="active_users", theme="retention", segment="rail=bank")
    answer(con, "How many new users were there?", metric="new_users")
    answer(con, "What do we know about recurring bills?")
    answer(con, "Why did refunds increase?")


if __name__ == "__main__":
    main()
