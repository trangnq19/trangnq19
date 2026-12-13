-- grain: one row per account x person, as of today (snapshot, no history)
-- key:   (account_id, person_id)
-- note:  never use this table to size an account in a past month; see derived/account_month
SELECT
  account_id,
  person_id,
  role,
  member_status = 'active' AS is_active
FROM raw_membership
WHERE person_id IS NOT NULL AND person_id <> '0'
