-- removing parents is only safe if children always add up to them
SELECT p.txn_id, p.amount, SUM(c.amount) AS children_amount
FROM raw_ledger AS p
JOIN raw_ledger AS c ON c.parent_txn_id = p.txn_id
WHERE p.txn_type = 'split_parent'
GROUP BY p.txn_id, p.amount
HAVING p.amount <> SUM(c.amount)
