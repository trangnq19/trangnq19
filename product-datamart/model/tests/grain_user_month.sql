SELECT person_id, month, COUNT(*) AS n FROM user_month GROUP BY 1, 2 HAVING COUNT(*) > 1
