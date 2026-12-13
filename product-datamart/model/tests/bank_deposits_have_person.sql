-- the identity trap: bank top-ups must still resolve to a person
SELECT txn_id FROM txn_fact
WHERE txn_type = 'deposit_bank' AND person_id IS NULL
  AND txn_id NOT IN (SELECT txn_id FROM raw_ledger WHERE bank_payer_id = '0' OR bank_payer_id IS NULL)
