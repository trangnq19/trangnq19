-- txn_fact must have exactly one row per txn_id
SELECT txn_id, COUNT(*) AS n FROM txn_fact GROUP BY txn_id HAVING COUNT(*) > 1
