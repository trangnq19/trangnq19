SELECT
  order_id,
  user_id,
  service,
  CASE
    WHEN service LIKE 'bike%'  THEN 'bike'
    WHEN service LIKE 'bulky%' THEN 'bulky'
    WHEN service LIKE '%truck' THEN 'truck'
    ELSE 'intercity'
  END                                     AS service_line,
  arg_max(status, updated_at) = 'completed' AS is_completed,
  created_at,
  gsv,
  NULLIF(promo_code, '') IS NOT NULL      AS has_promo
FROM raw_order_log
GROUP BY order_id, user_id, service, created_at, gsv, promo_code
