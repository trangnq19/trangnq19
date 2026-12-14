SELECT c.device_id
FROM user_profile AS c
JOIN user_profile_prev AS p ON p.device_id = c.device_id
JOIN insider_upsert AS x ON x.device_id = c.device_id
WHERE CAST(c AS VARCHAR) = CAST(p AS VARCHAR)
