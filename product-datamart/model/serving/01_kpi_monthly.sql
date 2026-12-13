-- grain: one row per month. No new logic here: only joins and counts of derived tables.
WITH life AS (
  SELECT
    month,
    COUNT(*) FILTER (WHERE lifecycle = 'new')         AS new_users,
    COUNT(*) FILTER (WHERE lifecycle = 'retained')    AS retained_users,
    COUNT(*) FILTER (WHERE lifecycle = 'resurrected') AS resurrected_users,
    COUNT(*) FILTER (WHERE lifecycle = 'churned')     AS churned_users
  FROM lifecycle
  GROUP BY month
),
usage AS (
  SELECT month, COUNT(*) AS active_users, SUM(deposit_amount) AS deposit_amount
  FROM user_month
  GROUP BY month
),
accounts AS (
  SELECT month, COUNT(*) AS active_accounts
  FROM account_month
  GROUP BY month
)
SELECT
  u.month,
  u.active_users,
  l.new_users,
  l.retained_users,
  l.resurrected_users,
  l.churned_users,
  a.active_accounts,
  u.deposit_amount
FROM usage AS u
JOIN life AS l USING (month)
JOIN accounts AS a USING (month)
ORDER BY u.month
