# 3. Lookup engine

The browser never computes a number; it looks one up. The runnable version is [`engine/lookup.py`](../engine/lookup.py).

![Lookup decision: if more dimensions than k, no number; distinct counts are read only from an exact combination and never across an exclusion or multi-value filter; additive values are read exactly or added up from the smallest finer combination](../assets/lookup-rules.svg)

## The rules

Let S be the dimensions on rows, header and filters together.

| # | Situation | Result |
|---|---|---|
| 1 | More dimensions in S than k | No number: outside the pre-computed depth |
| 2 | A combination equal to S exists | Read it |
| 3 | No equal combination; value is additive | Add up the smallest combination that contains S |
| 4 | No equal combination; value is a distinct count | No number |
| 5 | Distinct count with an "is not" filter, or with several "is" values | No number: the users of A ∪ B cannot be rebuilt from A and B |

Rule 5 is the one people find surprising. "Everyone except failed transactions" sounds like total minus failed. For people it is not: a user with one failed and one successful transaction is in both groups.

The run proves each rule against the built cube:

```text
  lookup rules
    pass  exact combination is read as is
    pass  additive value rolls up from a finer combination
    pass  distinct value is never rolled up across a multi-value filter
    pass  additive value may sum a multi-value filter
    pass  distinct value with an exclusion filter has no number
    pass  more dimensions than k has no number
    pass  distinct total is read from the coarser combination, not summed
    pass  average rolls up from (sum, count), not from averages
```

## Totals

A pivot of active users by month and rail has three kinds of totals, and none of them is a sum:

| Total | Read from |
|---|---|
| Row total (one month, all rails) | the combination without the header dimension |
| Column total (one rail, all months) | the combination without the row dimension |
| Grand total | the combination with only the filters |

This is why a pivot needs at most k dimensions including its totals. A pivot that fits in k always has its totals in the cube.

## Distinct total ⇄ sum of rows

The first production version showed a "Total" row that added the rows. Measured across every cube once the rule was enforced:

| Cube · split · value | Sum of rows ÷ distinct total |
|---|---|
| Payment-link payers by month | 11.5× |
| Receivers by month | 3.35× |
| Account owners by month | 3.35× |
| Transaction receivers by month | 3.14× |
| Transactions by month | 1.00× |

Almost every split overlaps, but not all, and the same value can overlap on one dimension and not on another. So overlap is not labelled per field. The table header shows a toggle, "◉ Distinct total ⇄ Sum of rows", only when the two actually differ for the slice on screen.

## "No number" says why

An empty cell is only useful if the user can act on it. Every "no number" carries its reason: outside the depth, a distinct count under an exclusion, a field not in this table. Removing one field from a four-dimension pivot always brings it back inside the cube.
