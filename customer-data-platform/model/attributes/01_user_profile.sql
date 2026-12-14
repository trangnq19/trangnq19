WITH s AS (
  SELECT
    as_of,
    CAST(as_of AS TIMESTAMP) + INTERVAL 1 DAY AS cutoff
  FROM snapshot
),
p AS (
  SELECT
    x.device_id,
    x.install_datetime,
    x.push_opt_in,
    CASE WHEN x.signup_datetime < s.cutoff THEN x.user_id END         AS user_id,
    CASE WHEN x.signup_datetime < s.cutoff THEN x.uuid END            AS uuid,
    CASE WHEN x.signup_datetime < s.cutoff THEN x.signup_datetime END AS signup_datetime,
    x.city,
    x.user_type,
    x.signup_source
  FROM person AS x, s
  WHERE x.install_datetime < s.cutoff
),
o AS (
  SELECT order_fact.*, s.cutoff
  FROM order_fact, s
  WHERE order_fact.created_at < s.cutoff
),
ord AS (
  SELECT
    user_id,
    COUNT(*) FILTER (WHERE is_completed AND created_at >= cutoff - INTERVAL 7 DAY)       AS order_count_7d,
    COUNT(*) FILTER (WHERE is_completed AND created_at >= cutoff - INTERVAL 30 DAY)      AS order_count_30d,
    COUNT(*) FILTER (WHERE is_completed AND created_at >= cutoff - INTERVAL 60 DAY
                                        AND created_at <  cutoff - INTERVAL 30 DAY)      AS order_count_prev_30d,
    COALESCE(SUM(gsv) FILTER (WHERE is_completed AND created_at >= cutoff - INTERVAL 30 DAY), 0) AS gsv_30d,
    COUNT(*) FILTER (WHERE is_completed AND has_promo AND created_at >= cutoff - INTERVAL 7 DAY) AS promo_order_count_7d,
    CAST(MIN(created_at) FILTER (WHERE is_completed) AS DATE)                            AS first_order_date,
    CAST(MAX(created_at) FILTER (WHERE is_completed) AS DATE)                            AS last_order_date,
    CAST(MAX(created_at) FILTER (WHERE is_completed AND service_line = 'bike') AS DATE)  AS last_bike_order_date,
    CAST(MAX(created_at) FILTER (WHERE is_completed AND service_line = 'bulky') AS DATE) AS last_bulky_order_date,
    CAST(MAX(created_at) FILTER (WHERE is_completed AND service_line = 'truck') AS DATE) AS last_truck_order_date
  FROM o
  GROUP BY user_id
),
ev AS (
  SELECT
    e.device_id,
    CAST(MAX(e.event_datetime) AS DATE) AS last_event_date,
    BOOL_OR(e.event_name = 'recipient_details_screen_show'
            AND e.event_datetime >= s.cutoff - INTERVAL 7 DAY) AS has_demand_7d
  FROM raw_app_events AS e, s
  WHERE e.event_datetime < s.cutoff
  GROUP BY e.device_id
),
sub AS (
  SELECT
    x.user_id,
    MAX(x.end_date) AS subscription_end_date
  FROM raw_subscriptions AS x, s
  WHERE x.start_date <= s.as_of
  GROUP BY x.user_id
),
tk AS (
  SELECT
    t.user_id,
    COUNT(*) FILTER (WHERE t.opened_at >= s.cutoff - INTERVAL 30 DAY) AS ticket_count_30d,
    arg_max(t.csat, t.opened_at) FILTER (WHERE t.csat IS NOT NULL)    AS last_csat
  FROM ticket_fact AS t, s
  WHERE t.opened_at < s.cutoff
  GROUP BY t.user_id
)
SELECT
  COALESCE(p.uuid, 'anon:' || p.device_id)                 AS profile_key,
  p.device_id,
  p.user_id,
  p.uuid,
  p.push_opt_in,
  CAST(p.install_datetime AS DATE)                         AS install_date,
  CAST(p.signup_datetime AS DATE)                          AS signup_date,
  GREATEST(ev.last_event_date, ord.last_order_date)        AS last_active_date,
  p.city,
  p.user_type,
  p.signup_source,
  COALESCE(ord.order_count_7d, 0)                          AS order_count_7d,
  COALESCE(ord.order_count_30d, 0)                         AS order_count_30d,
  COALESCE(ord.order_count_prev_30d, 0)                    AS order_count_prev_30d,
  COALESCE(ord.gsv_30d, 0)                                 AS gsv_30d,
  COALESCE(ord.promo_order_count_7d, 0)                    AS promo_order_count_7d,
  ord.first_order_date,
  ord.last_order_date,
  ord.last_bike_order_date,
  ord.last_bulky_order_date,
  ord.last_truck_order_date,
  CASE
    WHEN sub.user_id IS NULL                THEN 'never'
    WHEN sub.subscription_end_date >= s.as_of THEN 'active'
    ELSE 'expired'
  END                                                      AS subscription_status,
  sub.subscription_end_date,
  COALESCE(ev.has_demand_7d, FALSE)                        AS has_demand_7d,
  COALESCE(tk.ticket_count_30d, 0)                         AS ticket_count_30d,
  tk.last_csat,
  CASE
    WHEN p.user_id IS NULL                                        THEN 'install_no_signup'
    WHEN ord.first_order_date IS NULL                             THEN 'lead'
    WHEN ord.last_order_date < s.as_of - INTERVAL 60 DAY          THEN 'long_inactive'
    WHEN ord.last_order_date < s.as_of - INTERVAL 30 DAY          THEN 'recent_inactive'
    WHEN ord.first_order_date >= s.as_of - INTERVAL 29 DAY        THEN 'onboarding'
    WHEN ord.order_count_prev_30d > 0
     AND ord.order_count_30d <= 0.9 * ord.order_count_prev_30d    THEN 'declining'
    ELSE 'active'
  END                                                      AS lifecycle_stage
FROM p
CROSS JOIN s
LEFT JOIN ord ON ord.user_id = p.user_id
LEFT JOIN ev  ON ev.device_id = p.device_id
LEFT JOIN sub ON sub.user_id = p.user_id
LEFT JOIN tk  ON tk.user_id = p.user_id
