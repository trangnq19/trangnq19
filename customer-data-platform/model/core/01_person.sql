SELECT
  d.device_id,
  d.install_datetime,
  d.push_opt_in = 1                       AS push_opt_in,
  NULLIF(d.user_id, '')                   AS user_id,
  u.uuid,
  u.signup_datetime,
  u.city,
  u.user_type,
  u.signup_source
FROM raw_devices AS d
LEFT JOIN raw_users AS u ON u.user_id = NULLIF(d.user_id, '')
