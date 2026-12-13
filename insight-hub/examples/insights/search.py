"""Find the findings that go with a number.

A finding meets a number through shared vocabulary: the same theme and the same
segment name the datamart uses. Text search covers questions that do not map to
a segment.

Only reviewed findings are returned, each with its evidence and source. A weak
match is flagged, so a loose association is never presented as an explanation.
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


def vocab_score(insight, theme, segment):
    """Same segment is the strong link; same theme narrows it."""
    if not segment or insight["segment"] != segment:
        return 0
    return 3 + (2 if theme and insight["theme"] == theme else 0)


def find(question="", theme=None, segment=None, limit=4):
    toks, phrase = tokens(question), fold(question).strip()
    scored = []
    for ins in INSIGHTS:
        if not ins.get("validated_by"):
            continue                                # unreviewed findings never reach an answer
        if segment and ins["segment"] not in (segment, "all"):
            continue                                # about a different segment
        v, w = vocab_score(ins, theme, segment), word_score(ins, toks, phrase)
        if v or w >= 2:
            scored.append((v, w, ins))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    top = scored[:limit]
    weak = not top or (top[0][0] == 0 and top[0][1] < max(2, (len(toks) + 1) // 2))
    return [{"match": "segment" if v else "words", **ins} for v, w, ins in top], weak
