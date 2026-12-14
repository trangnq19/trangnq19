SELECT u.profile_key, u.signup_date, u.last_order_date, u.last_active_date
FROM user_profile AS u, snapshot AS s
WHERE u.signup_date > s.as_of
   OR u.last_order_date > s.as_of
   OR u.last_active_date > s.as_of
