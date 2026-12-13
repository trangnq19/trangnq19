-- BigQuery. Same-day-count windows for every month, so the current month is
-- compared with earlier months over the same number of days.
-- Schema is illustrative: analytics.txn_fact(txn_date DATE, user_id STRING, ...)
--
-- A user is active in window D1..N exactly when their first active day of the
-- month is <= N. So one GROUP BY per user-month is enough; the windows are then
-- plain counts, with no COUNT(DISTINCT) and no row multiplication.

DECLARE first_month DATE DEFAULT DATE '2025-01-01';

-- One cutoff for the whole dashboard: the latest date every source has reached.
DECLARE cutoff DATE DEFAULT (
  SELECT MIN(latest) FROM (
    SELECT MAX(txn_date)   AS latest FROM analytics.txn_fact   WHERE txn_date   >= first_month
    UNION ALL
    SELECT MAX(event_date) AS latest FROM analytics.event_fact WHERE event_date >= first_month
  )
);
DECLARE cutoff_day INT64 DEFAULT EXTRACT(DAY FROM cutoff);

WITH user_month AS (
  SELECT
    DATE_TRUNC(txn_date, MONTH)      AS month,
    user_id,
    MIN(EXTRACT(DAY FROM txn_date))  AS first_active_day
  FROM analytics.txn_fact
  WHERE txn_date BETWEEN first_month AND cutoff
  GROUP BY month, user_id
)

SELECT
  month,
  COUNTIF(first_active_day <= 7)           AS users_d7,
  COUNTIF(first_active_day <= 14)          AS users_d14,
  COUNTIF(first_active_day <= 21)          AS users_d21,
  COUNTIF(first_active_day <= cutoff_day)  AS users_mtd,
  COUNT(*)                                 AS users_full,
  -- a window is shown only if the month has reached its last day
  DATE_ADD(month, INTERVAL 6 DAY)  <= cutoff  AS has_d7,
  DATE_ADD(month, INTERVAL 13 DAY) <= cutoff  AS has_d14,
  DATE_ADD(month, INTERVAL 20 DAY) <= cutoff  AS has_d21,
  month < DATE_TRUNC(cutoff, MONTH)           AS has_full
FROM user_month
GROUP BY month
ORDER BY month;
