WITH s AS (
  SELECT CAST(as_of AS TIMESTAMP) + INTERVAL 1 DAY AS cutoff FROM snapshot
),
last_status AS (
  SELECT order_id, arg_max(status, updated_at) AS status, MAX(gsv) AS gsv, MIN(created_at) AS created_at
  FROM raw_order_log
  GROUP BY order_id
),
direct AS (
  SELECT COUNT(*) AS n, COALESCE(SUM(gsv), 0) AS gsv
  FROM last_status AS l, s
  WHERE l.status = 'completed'
    AND l.created_at >= s.cutoff - INTERVAL 30 DAY
    AND l.created_at <  s.cutoff
),
model AS (
  SELECT SUM(order_count_30d) AS n, SUM(gsv_30d) AS gsv FROM user_profile
)
SELECT direct.n, model.n, direct.gsv, model.gsv
FROM direct, model
WHERE direct.n <> model.n OR direct.gsv <> model.gsv
