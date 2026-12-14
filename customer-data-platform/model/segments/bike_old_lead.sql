SELECT u.profile_key
FROM user_profile AS u, snapshot AS s
WHERE u.lifecycle_stage = 'lead'
  AND u.signup_date < s.as_of - INTERVAL 30 DAY
