"""Send a question to the right kind of evidence.

In production this is a set of written rules the assistant follows when it picks
a tool. The same rules are applied here with keywords, to show the routing.

  number     a figure for one period                       -> metric layer
  trend      how a figure moved                            -> metric layer, several periods
  why        behavior, motive, "why do users ..."          -> research first, then the number beside it
  concluded  "what do we know / what did we conclude"      -> reviewed insights only
"""
import re

RULES = [
    ("why",       r"\bwhy\b|\breason|\bmotiv|what do (people|users) (say|think|feel)|\bfeel\b"),
    ("trend",     r"\btrend\b|over time|\bchang|\bgrow|\bdrop|\bincreas|\bdecreas"),
    ("concluded", r"what do we know|what did we (conclude|learn)|\bfindings?\b"),
    ("number",    r"how many|how much|\bnumber of\b|\bcount\b|\btotal\b"),
]


def route(question):
    q = question.lower()
    for name, pattern in RULES:
        if re.search(pattern, q):
            return name
    return "concluded"
