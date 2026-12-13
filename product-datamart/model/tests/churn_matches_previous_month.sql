-- everyone active last month is either retained or churned this month
SELECT cur.month
FROM kpi_monthly AS cur
JOIN kpi_monthly AS prev ON prev.month = CAST(cur.month - INTERVAL 1 MONTH AS DATE)
WHERE prev.active_users <> cur.retained_users + cur.churned_users
