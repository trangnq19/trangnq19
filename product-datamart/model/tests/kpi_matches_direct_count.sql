-- external check: the serving table must agree with an independent count
-- taken straight from txn_fact, not through user_month
WITH direct AS (
  SELECT DATE_TRUNC('month', txn_date) AS month, COUNT(DISTINCT person_id) AS active_users
  FROM txn_fact
  WHERE is_user_action AND counts_for_activity AND person_id IS NOT NULL
  GROUP BY 1
)
SELECT month, k.active_users AS kpi, d.active_users AS direct
FROM kpi_monthly AS k
FULL JOIN direct AS d USING (month)
WHERE k.active_users IS DISTINCT FROM d.active_users
