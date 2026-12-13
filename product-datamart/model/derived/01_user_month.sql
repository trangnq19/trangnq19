-- grain: one row per person x month in which the person did a counted user action
-- key:   (person_id, month)
SELECT
  person_id,
  DATE_TRUNC('month', txn_date)                                         AS month,
  COUNT(*)                                                              AS txn_count,
  SUM(CASE WHEN counts_for_money AND txn_type LIKE 'deposit%' THEN amount ELSE 0 END)
                                                                        AS deposit_amount,
  MIN(txn_datetime)                                                     AS first_txn_datetime
FROM txn_fact
WHERE is_user_action
  AND counts_for_activity
  AND person_id IS NOT NULL
GROUP BY person_id, DATE_TRUNC('month', txn_date)
