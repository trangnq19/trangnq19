SELECT x.device_id
FROM insider_upsert AS x
WHERE x.action = 'identify'
  AND (x.previous_key NOT LIKE 'anon:%' OR x.uuid IS NULL)
