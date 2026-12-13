-- BigQuery. Distinct users for any date range without storing every pair of dates.

DECLARE range_start DATE DEFAULT DATE '2025-06-10';
DECLARE range_end   DATE DEFAULT DATE '2025-07-03';

-- 1. Once a day: store one HyperLogLog sketch per day instead of a count.
--    Precision 20 gives a standard error of about 0.1%.
CREATE TABLE IF NOT EXISTS analytics.daily_user_sketch
PARTITION BY activity_date AS
SELECT
  txn_date AS activity_date,
  HLL_COUNT.INIT(user_id, 20) AS user_sketch
FROM analytics.txn_fact
WHERE txn_date >= DATE '2025-01-01'
GROUP BY txn_date;

-- 2. Any range: merge the daily sketches. Sketches containing the same user
--    merge without double counting, unlike daily counts.
SELECT
  range_start,
  range_end,
  HLL_COUNT.MERGE(user_sketch) AS approx_users
FROM analytics.daily_user_sketch
WHERE activity_date BETWEEN range_start AND range_end;
