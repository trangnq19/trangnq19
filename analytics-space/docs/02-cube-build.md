# 2. Cube build

The generator is [`engine/build_cubes.py`](../engine/build_cubes.py).

## Every combination in one scan

Running one query per combination would scan the source 93 times for an 8-dimension table. `GROUPING SETS` computes them all in one pass, and the list of sets is generated, not typed:

```python
def grouping_sets(dims, k):
    return [c for r in range(min(k, len(dims)) + 1) for c in itertools.combinations(dims, r)]
```

```sql
SELECT month, rail, user_type, action, role, status,
       GROUPING(month) AS g_month, GROUPING(rail) AS g_rail, ...,
       COUNT(DISTINCT user_id) AS active_users,
       SUM(amount_in)          AS tpv_in,
       SUM(amount) AS avg_amount__sum, COUNT(amount) AS avg_amount__cnt
FROM txn
GROUP BY GROUPING SETS ((), (month), (rail), ..., (month, rail, status), ...)
```

Every `COUNT(DISTINCT …)` is computed at its own combination by the warehouse. Nothing distinct is ever derived from a finer combination later.

## Real NULL vs rolled-up NULL

In a `GROUPING SETS` result, a NULL in the `rail` column can mean two different things: the row is a total over all rails, or the rail is genuinely unknown. The generator never reads the value to decide. It reads the `GROUPING()` flag:

| `user_type` value | `g_user_type` | Meaning | Stored as |
|---|---|---|---|
| `new` | 0 | real value | `new` |
| NULL | 0 | real, unknown user type | `∅` |
| NULL | 1 | rolled up, all user types | not part of this combination |

The synthetic data has 2% of rows with no user type on purpose. Dropping them, or mistaking them for a total, fails the gates (see the [mutation check](../mutation_check.py)).

## File format

Cubes ship to the browser, so the format is compact and sparse:

```json
{
  "table": "transaction",
  "k": 3,
  "dims": ["month", "rail", "user_type", "action", "role", "status"],
  "dimValues": {"month": ["2025-01", "..."], "rail": ["bank", "wallet"], "user_type": ["new", "reactivated", "retained", "∅"]},
  "values": ["active_users", "tpv_in", "tpv_out", "transactions", "txn_rows", "receivers", "avg_amount"],
  "additive": {"active_users": false, "tpv_in": true, "avg_amount": "parts"},
  "sets": [
    {"dims": [],     "rows": [[4000, 2848270000, "...", ["<sum>", "<count>"]]]},
    {"dims": [0, 1], "rows": [[0, 0, 167, "..."], [0, 1, 283, "..."]]}
  ]
}
```

- Dimension values are stored once and referenced by index.
- Only combinations that have data are written.
- An average is stored as `[sum, count]` so two cells merge to (s₁ + s₂) / (c₁ + c₂), never to the mean of two averages.

## Monthly and daily

The same generator builds a daily cube by swapping the time dimension. A daily cube has about 30 times the rows of a monthly one, so daily cubes cover a shorter window. The lookup engine does not care which grain it reads.

## Cost

In production one daily refresh of every cube scanned about 112 GB in total across the three products, by rebuilding the full history each time. Incremental builds, appending only the newest period, are the obvious next step and are not done yet.
