-- new + retained + resurrected must equal active users, every month
SELECT month, active_users, new_users + retained_users + resurrected_users AS labelled
FROM kpi_monthly
WHERE active_users <> new_users + retained_users + resurrected_users
