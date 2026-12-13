-- money in txn_fact must equal money in the raw ledger counted once:
-- children and stand-alone rows, never the split parents on top of their children
WITH raw AS (
  SELECT SUM(amount) AS amount, COUNT(*) AS n FROM raw_ledger WHERE txn_type <> 'split_parent'
),
fact AS (
  SELECT SUM(amount) AS amount, COUNT(*) AS n FROM txn_fact
)
SELECT raw.amount AS raw_amount, fact.amount AS fact_amount, raw.n AS raw_rows, fact.n AS fact_rows
FROM raw, fact
WHERE raw.amount <> fact.amount OR raw.n <> fact.n
