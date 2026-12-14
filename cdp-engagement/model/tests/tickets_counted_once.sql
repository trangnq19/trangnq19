WITH s AS (
  SELECT CAST(as_of AS TIMESTAMP) + INTERVAL 1 DAY AS cutoff FROM snapshot
),
direct AS (
  SELECT COUNT(DISTINCT t.ticket_id) AS n
  FROM raw_tickets AS t, s
  WHERE CAST(t.opened_at AS TIMESTAMP) >= s.cutoff - INTERVAL 30 DAY
    AND CAST(t.opened_at AS TIMESTAMP) <  s.cutoff
)
SELECT direct.n, model.n
FROM direct, (SELECT SUM(ticket_count_30d) AS n FROM user_profile) AS model
WHERE direct.n <> model.n
