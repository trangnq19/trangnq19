-- Postgres. The insight store: one row per reviewed finding.
CREATE TABLE insight (
  id            text PRIMARY KEY,
  statement     text NOT NULL,          -- one sentence, a conclusion, not a topic
  quote         text,                   -- the participant's own words, for research findings
  evidence      text,                   -- the number that supports it, with its period
  source_type   text NOT NULL,          -- interview | survey | analysis
  source_ref    text NOT NULL,          -- which session, wave or report
  confidence    text NOT NULL CHECK (confidence IN ('low', 'medium', 'high')),
  validated_by  text,                   -- reviewer; NULL means not yet approved, so not shown
  validated_at  date,
  tags          text[] NOT NULL DEFAULT '{}',

  -- link keys: the same vocabulary as the metric layer
  metric        text,                   -- a key of metrics.yaml, e.g. 'active_users'
  dims          jsonb NOT NULL DEFAULT '{}'   -- dimension values from dimensions.yaml, e.g. {"rail": "bank"}
);

CREATE INDEX insight_metric_idx ON insight (metric);
CREATE INDEX insight_dims_idx   ON insight USING gin (dims);
CREATE INDEX insight_tags_idx   ON insight USING gin (tags);
