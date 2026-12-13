SELECT person_id, month, COUNT(*) AS n FROM lifecycle GROUP BY 1, 2 HAVING COUNT(*) > 1
