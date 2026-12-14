SELECT DISTINCT
  ticket_id,
  user_id,
  channel,
  opened_at,
  TRY_CAST(csat AS INTEGER)              AS csat
FROM raw_tickets
