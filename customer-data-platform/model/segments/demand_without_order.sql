SELECT profile_key
FROM user_profile
WHERE has_demand_7d
  AND order_count_7d = 0
  AND user_type = 'sme'
