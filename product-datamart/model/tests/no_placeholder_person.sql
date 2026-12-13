-- a placeholder id that survives core would merge unrelated rows into one person
SELECT txn_id FROM txn_fact WHERE person_id IN ('0', '')
UNION ALL
SELECT 0 FROM membership WHERE person_id IN ('0', '')
