-- grain: one row per person x month, from the person's first active month onward,
--        for months the person is active plus the first month they are not (churn)
-- key:   (person_id, month)
-- label: new | retained | resurrected | churned
WITH bounds AS (
  SELECT MIN(month) AS first_month, MAX(month) AS last_month FROM user_month
),
months AS (
  -- a continuous series, so a month with no activity at all still counts as a gap
  SELECT CAST(m AS DATE) AS month
  FROM bounds, generate_series(first_month, last_month, INTERVAL 1 MONTH) AS s(m)
),
first_month AS (
  SELECT person_id, MIN(month) AS first_month FROM user_month GROUP BY person_id
),
spine AS (
  SELECT f.person_id, m.month, f.first_month
  FROM first_month AS f
  JOIN months AS m ON m.month >= f.first_month
),
flagged AS (
  SELECT
    s.person_id,
    s.month,
    s.first_month,
    u.person_id IS NOT NULL                                              AS is_active,
    LAG(u.person_id IS NOT NULL) OVER (PARTITION BY s.person_id ORDER BY s.month)
                                                                         AS was_active
  FROM spine AS s
  LEFT JOIN user_month AS u USING (person_id, month)
)
SELECT
  person_id,
  month,
  CASE
    WHEN is_active AND month = first_month THEN 'new'
    WHEN is_active AND was_active          THEN 'retained'
    WHEN is_active                         THEN 'resurrected'
    WHEN was_active                        THEN 'churned'
  END AS lifecycle
FROM flagged
WHERE is_active OR was_active
