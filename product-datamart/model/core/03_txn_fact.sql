-- grain:   one row per movement of money (child rows only, parents removed)
-- key:     txn_id
-- partition (in a warehouse): txn_date
--
-- Resolves every trap of the raw ledger once, so no downstream query has to:
--   person id lives in a different column for bank top-ups
--   split transfers: the parent duplicates its children
--   status meant something else before STATUS_FIX_DATE
--   placeholder ids
WITH params AS (
  SELECT DATE '2025-03-01' AS status_fix_date
),
ledger AS (
  SELECT
    txn_id,
    txn_type,
    account_id,
    CASE WHEN txn_type = 'deposit_bank' THEN bank_payer_id ELSE user_id END AS person_id,
    status,
    created_at                          AS txn_datetime,
    CAST(created_at AS DATE)            AS txn_date,
    amount
  FROM raw_ledger
  WHERE txn_type <> 'split_parent'
)
SELECT
  l.txn_id,
  l.txn_type,
  l.account_id,
  NULLIF(l.person_id, '0')                                      AS person_id,
  l.txn_type IN ('deposit_wallet', 'deposit_bank', 'withdraw', 'transfer_out')
                                                                  AS is_user_action,
  l.status,
  -- counting people: completed or later refunded; before the fix, status was not reliable
  (l.txn_date < p.status_fix_date AND l.status <> 'failed')
    OR l.status IN ('success', 'refunded')                        AS counts_for_activity,
  -- counting money: only what settled
  (l.txn_date < p.status_fix_date AND l.status <> 'failed')
    OR l.status = 'success'                                       AS counts_for_money,
  l.txn_datetime,
  l.txn_date,
  l.amount
FROM ledger AS l
CROSS JOIN params AS p
