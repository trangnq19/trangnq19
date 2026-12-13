-- grain: one row per account x month with any counted user action
-- key:   (account_id, month)
-- size is measured from behavior in the month, not from today's membership snapshot
SELECT
  account_id,
  DATE_TRUNC('month', txn_date)       AS month,
  COUNT(DISTINCT person_id)           AS transacting_people,
  CASE
    WHEN COUNT(DISTINCT person_id) = 1 THEN '1'
    WHEN COUNT(DISTINCT person_id) = 2 THEN '2'
    WHEN COUNT(DISTINCT person_id) <= 5 THEN '3-5'
    ELSE '6+'
  END                                 AS size_bucket
FROM txn_fact
WHERE is_user_action AND counts_for_activity AND person_id IS NOT NULL
GROUP BY account_id, DATE_TRUNC('month', txn_date)
