SELECT profile_key
FROM user_profile
WHERE lifecycle_stage = 'install_no_signup'
  AND push_opt_in
