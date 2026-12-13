"""Find the insights that explain a number.

Two ways to match, strongest first:
  1. keys   the insight is tagged with the same metric and dimension values as the number
  2. words  token-scored text search, for questions that do not map to a metric

Only reviewed insights are returned. A weak match is flagged, so a person or an
assistant does not present a loose association as an explanation.
"""
import json
import re
import unicodedata
from pathlib import Path

INSIGHTS = json.loads(Path(__file__).with_name("insights.json").read_text())
STOP = set("the a an of in on to do did does why what how is are was and or for from this that not about say "
           "people user users they it less more come back".split())


def fold(text):
    """Lower-case and strip accents, so 'nạp tiền' matches 'nap tien'."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def tokens(text):
    """Whole words, minus stop words, with a plural 's' removed so 'bills' matches 'bill'."""
    words = re.findall(r"[a-z0-9]+", fold(text))
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if w not in STOP and len(w) > 1]


def word_score(insight, toks, phrase):
    text = " ".join(str(v) for v in insight.values() if v)
    have, hay = set(tokens(text)), fold(text)
    score = sum(1 for t in set(toks) if t in have)
    if len(phrase) >= 3 and phrase in hay:
        score += len(toks) + 1                      # an exact phrase beats scattered words
    return score


def key_score(insight, metric, dims):
    if not metric or insight.get("metric") != metric:
        return 0
    asked = dims or {}
    for d, v in insight["dims"].items():
        if asked.get(d) != v:
            return 0                                # about another slice of this metric: not this number
    return 2 + 2 * len(insight["dims"])             # the more specific the shared slice, the stronger


def find(question="", metric=None, dims=None, limit=3):
    toks, phrase = tokens(question), fold(question).strip()
    scored = []
    for ins in INSIGHTS:
        if not ins.get("validated_by"):
            continue                                # unreviewed findings never reach an answer
        k, w = key_score(ins, metric, dims), word_score(ins, toks, phrase)
        if any(d in ins["dims"] and ins["dims"][d] != v for d, v in (dims or {}).items()):
            continue                                # explicitly about a different slice
        if k or w >= 2:
            scored.append((k, w, ins))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    top = scored[:limit]
    weak = not top or (top[0][0] == 0 and top[0][1] < max(2, (len(toks) + 1) // 2))
    return [{"match": "keys" if k else "words", **ins} for k, w, ins in top], weak
