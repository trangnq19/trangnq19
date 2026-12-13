# 2. Semantic cube space

A drag-and-drop pivot over product data, where every cell is either an exact number or an explicit "no number". Never an estimate.

## Step 0. The naive version and why it fails

The obvious design is to store the finest breakdown (for example, users by month × payment rail × segment) and let the front end add rows up when someone drops a dimension.

That works for money. It does not work for **people**.

Toy data, 5 transactions from 3 users:

| user | month | rail |
|---|---|---|
| A | Jun | wallet |
| A | Jun | bank |
| A | Jul | wallet |
| B | Jun | wallet |
| C | Jul | bank |

| Question | Adding up the fine cells | Correct answer |
|---|---|---|
| Users in June | wallet 2 + bank 1 = **3** | A, B = **2** |
| Users in Jun + Jul | 2 + 2 = **4** | A, B, C = **3** |

User A appears in more than one cell, so every sum double counts. Distinct counts are **non-additive**: the total cannot be rebuilt from the parts.

The tool this replaced had the same problem in a different form. Fields that were not pre-computed were filled with fixed shares of the total (for example "wallet = 60% of users"). The numbers looked precise and were made up.

## Step 1. Pre-compute every combination

If the front end may never add distinct counts, then every combination of dimensions a user can ask for has to be computed by the warehouse, with its own `COUNT(DISTINCT …)`.

With 8 dimensions there are 2⁸ = 256 combinations. That is too many files and too much scan for a daily job, and most of those combinations are never used.

## Step 2. Cap the depth at K = 3

People pivot on one, two, sometimes three dimensions at once. Almost never four.

| Combinations kept | Count for 8 dimensions |
|---|---|
| Grand total | 1 |
| 1 dimension | 8 |
| 2 dimensions | 28 |
| 3 dimensions | 56 |
| **Total** | **93** (instead of 256) |

The cost of the cap is explicit: a 4-dimension pivot shows **"No number for this combination"**. That is a deliberate trade. A blank cell is safer than a wrong one.

## Step 3. One scan for all 93 combinations

Running 93 queries would scan the source table 93 times. `GROUPING SETS` computes every combination in a single pass:

```sql
SELECT
  month, rail, segment,
  GROUPING(month)   AS g_month,     -- 1 = this dimension is rolled up in this row
  GROUPING(rail)    AS g_rail,
  GROUPING(segment) AS g_segment,
  COUNT(DISTINCT user_id) AS users,     -- non-additive
  SUM(amount)             AS amount,    -- additive
  COUNT(*)                AS txn_count  -- additive
FROM txn
GROUP BY GROUPING SETS (
  (), (month), (rail), (segment),
  (month, rail), (month, segment), (rail, segment),
  (month, rail, segment)
);
```

The `GROUPING()` flags tell each output row which combination it belongs to, so the generator can file it under the right key. The list of sets is generated with `itertools.combinations`, not typed by hand. See [`examples/cube/build_cube.py`](../examples/cube/build_cube.py).

## Step 4. Tag every measure

Each measure carries a flag the front end must obey.

| Measure | Flag | Front end may |
|---|---|---|
| Amount, transaction count | additive | sum cells, for example to merge two selected months |
| Users, accounts | non-additive | only read the exact cell for the current set of dimensions |
| Average amount | stored as (sum, count) | compute sum ÷ count after summing both parts; never average the averages |

## Step 5. Lookup rules

The front end does not compute; it looks up. [`cubeLookup.ts`](../examples/cube/cubeLookup.ts) follows five rules:

1. Build the key from the dimensions currently on rows, columns and filters, sorted.
2. If that key is not in the cube (more than K dimensions), return "no number".
3. A filter with one value is a dimension in the key; read that value's cell.
4. A filter with several values: additive measures may sum the cells; non-additive measures return "no number", because the union of users cannot be rebuilt.
5. A "not equal to" filter on a non-additive measure returns "no number". Subtracting distinct counts is as wrong as adding them.

## Step 6. Self-checks before writing the file

The generator refuses to write a cube that fails any of these:

| Check | Catches |
|---|---|
| Grand total of `users` equals a separate `COUNT(DISTINCT)` over the whole table | A filter or join that dropped rows |
| For additive measures, children sum exactly to their parent | Rows filed under the wrong key |
| For non-additive measures, children sum to **at least** the parent | Groups lost on the way, for example rows with a NULL dimension value dropped by a join |
| Totals match an anchor number from an independent source | Definition drift between the cube and the official report |
| Every expected key exists | A combination silently missing from the output |

## What this bought

- No estimated numbers anywhere in the tool.
- Pivot response is a dictionary lookup, independent of data size.
- One warehouse scan per cube per day, with a dry-run cost ceiling before each run.
