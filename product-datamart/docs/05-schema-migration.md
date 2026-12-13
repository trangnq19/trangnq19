# 5. Schema changes

Changing a table that people read every day is the riskiest thing in the model. These are the patterns used.

## Renaming a partition or cluster column

The warehouse cannot rename a partition column in place, and `CREATE OR REPLACE` cannot change the partition spec.

```sql
-- 1. build the new table with the new name and the same partitioning
CREATE TABLE ds.txn_fact_NEW
PARTITION BY txn_date
CLUSTER BY account_id
AS SELECT * EXCEPT (created_day), created_day AS txn_date FROM ds.txn_fact;

-- 2. prove nothing was lost
ASSERT (SELECT COUNT(*) FROM ds.txn_fact_NEW) = (SELECT COUNT(*) FROM ds.txn_fact)
  AS 'row count changed';

-- 3. swap
DROP TABLE ds.txn_fact;
ALTER TABLE ds.txn_fact_NEW RENAME TO txn_fact;
ALTER TABLE ds.txn_fact SET OPTIONS (expiration_timestamp = NULL);
```

If the table requires a partition filter, switch that requirement off for the copy and back on after the swap.

## Renaming a table that is being read

Create a view with the old name pointing at the new table in the same script. Readers keep working; their queries are then moved one by one, and the view is dropped last.

## Statements that cannot be conditional

`ALTER TABLE IF EXISTS` does not apply to rename, drop or add column. When a table may not exist, the script reads the catalog first and runs the statement dynamically, so it is only parsed when the table is there:

```sql
IF EXISTS (SELECT 1 FROM ds.INFORMATION_SCHEMA.TABLES WHERE table_name = 'request_fact') THEN
  EXECUTE IMMEDIATE 'ALTER TABLE ds.request_fact RENAME COLUMN amt TO amount';
END IF;
```

## Before dropping anything

1. Search every SQL file and the semantic layer for the table name. Any reader left means no drop.
2. Check the file that builds the table: it may read its own column in a later step.
3. Back up with `CREATE TABLE TMP_... COPY`, 14-day expiry.
4. If a drop was wrong, restore from time travel within the retention window.

The first two rules exist because a table was once dropped while two downstream tables still read it; it had to be restored from time travel.

## Reviewing an upstream change

When an upstream team changes a source table, five questions are answered before accepting it:

1. Does any column keep its name but change its meaning?
2. Does any already-reported number change retroactively? If yes, say so; do not silently rewrite history.
3. Did the grain change? Compare rows per key before and after.
4. Did the null rate change, per slice and not only in total?
5. Are the assertions still green?
