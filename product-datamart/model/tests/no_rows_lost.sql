-- every raw row that is not a split parent must reach txn_fact
SELECT r.txn_id
FROM raw_ledger AS r
LEFT JOIN txn_fact AS t USING (txn_id)
WHERE r.txn_type <> 'split_parent' AND t.txn_id IS NULL
