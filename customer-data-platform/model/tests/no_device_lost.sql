SELECT d.device_id
FROM raw_devices AS d
CROSS JOIN snapshot AS s
LEFT JOIN user_profile AS u ON u.device_id = d.device_id
WHERE CAST(d.install_datetime AS TIMESTAMP) < CAST(s.as_of AS TIMESTAMP) + INTERVAL 1 DAY
  AND u.device_id IS NULL
