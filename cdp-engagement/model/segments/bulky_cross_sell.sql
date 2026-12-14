SELECT profile_key
FROM user_profile
WHERE last_bike_order_date IS NOT NULL
  AND last_bulky_order_date IS NULL
  AND lifecycle_stage IN ('active', 'onboarding')
