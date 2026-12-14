SELECT profile_key, COUNT(*)
FROM user_profile
GROUP BY profile_key
HAVING COUNT(*) > 1
