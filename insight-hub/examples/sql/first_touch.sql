-- BigQuery. Put each user in exactly one bucket per month: the bucket (here,
-- the payment rail) of their first transaction that month. Buckets are then
-- disjoint, so they add up to the total.

DECLARE month_start DATE DEFAULT DATE '2025-06-01';
DECLARE month_end   DATE DEFAULT LAST_DAY(month_start);

WITH txn AS (
  SELECT user_id, txn_datetime, txn_id, rail
  FROM analytics.txn_fact
  WHERE txn_date BETWEEN month_start AND month_end   -- partition filter
    AND user_id IS NOT NULL AND user_id != '0'        -- placeholder ids out before grouping
),

first_touch AS (
  -- ARRAY_AGG ... LIMIT 1 keeps one value per user while grouping.
  -- ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY ...) would sort and keep every row first.
  -- txn_id breaks ties so the result is deterministic.
  SELECT
    user_id,
    ARRAY_AGG(rail ORDER BY txn_datetime, txn_id LIMIT 1)[OFFSET(0)] AS first_rail
  FROM txn
  GROUP BY user_id
)

SELECT
  GROUPING(first_rail) = 1 AS is_total,
  first_rail,
  COUNT(*) AS users
FROM first_touch
GROUP BY GROUPING SETS ((first_rail), ())
ORDER BY is_total, first_rail;
