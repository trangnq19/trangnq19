# 1. Semantic layer

The catalog is what a business user sees before any number: which tables exist, what each one answers, and which fields can go where. It is also the contract the cube generator builds from. The runnable version is [`semantic/catalog.yaml`](../semantic/catalog.yaml).

## A table card

Each table in the data catalog shows:

| Part | Example | Why it is there |
|---|---|---|
| Business name and one line | "Transactions: money in and out of accounts each month" | People pick tables by question, not by table name |
| What it helps you know | "Who is active, how much moves, who is new or returning" | Sets expectations before dragging anything |
| Semantic fields | 13 business fields | The only fields that may go into a pivot |
| Raw columns | 68 warehouse columns, each with a meaning | Browsable for context, never pivoted directly |

The gap between 13 and 68 is deliberate. A raw column becomes a semantic field only after its meaning is settled and it has a place in a cube. A field whose definition was still contested was removed from the pivot zones until it was settled, rather than shown with a caveat.

## Zones

Every semantic field declares the zones it may go to:

| Zone | Holds | Example |
|---|---|---|
| Value | A (field, aggregation) pair | Active users = `COUNT(DISTINCT user_id)` |
| Row | A dimension shown down the side | Month, user type, action, role |
| Header | A dimension shown across the top | Rail, status, month |
| Filter | A dimension with "is" or "is not" | Status is success |

A field that is wrong in a zone cannot be dropped there. A categorical field cannot be summed; an ID cannot be averaged.

## Value = (field, aggregation)

Letting users choose an aggregation was useful, with one consequence that shapes everything after it: **additivity belongs to the pair, not the field.**

| Field | Aggregation | Additive? | Why offer it |
|---|---|---|---|
| `amount` | sum | yes | Money in and out |
| `amount` | average | as (sum, count) | Stored as two parts so it can be merged correctly |
| `txn_id` | count | yes | Raw rows; shown next to the distinct count on purpose |
| `txn_id` | distinct | no | Real transactions; bank top-ups are logged twice in the source |
| `user_id` | distinct | no | Active users |

Offering both counts of `txn_id` is not duplication. The source logs some transactions twice, and seeing 24,746 rows next to 19,300 transactions in the synthetic run makes that visible to a user instead of hiding it in a footnote.

Each aggregation adds one expression to every combination of the cube, so only fields with two meaningfully different aggregations get more than one.

## Depth per table

The catalog sets k, the deepest combination pre-computed, per table:

| Dimensions on the table | k | Combinations |
|---|---|---|
| 8 | 3 | 93 |
| 5 | 3 | 26 |
| 4 or fewer | full cube | 2ⁿ |

Small tables get every combination. Large ones stop at three, which covers what people actually build: one or two rows, one header, one filter.
