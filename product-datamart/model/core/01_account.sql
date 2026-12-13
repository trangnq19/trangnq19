-- grain: one row per account
-- key:   account_id
SELECT
  account_id,
  owner_id,
  CAST(created_date AS DATE) AS created_date,
  CAST(is_promo AS BOOLEAN)  AS is_promo
FROM raw_account
