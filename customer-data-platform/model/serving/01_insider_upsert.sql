SELECT
  CASE
    WHEN p.device_id IS NULL                       THEN 'insert'
    WHEN p.uuid IS NULL AND c.uuid IS NOT NULL     THEN 'identify'
    ELSE 'update'
  END              AS action,
  p.profile_key    AS previous_key,
  c.*
FROM user_profile AS c
LEFT JOIN user_profile_prev AS p ON p.device_id = c.device_id
WHERE p.device_id IS NULL
   OR CAST(c AS VARCHAR) <> CAST(p AS VARCHAR)
