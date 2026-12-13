-- Postgres. The insight store: one row per reviewed finding.
-- The same shape holds a finding from an analysis and a finding from research,
-- so the two kinds of evidence sit side by side and can be compared.
CREATE TABLE insight (
  id            text PRIMARY KEY,
  statement     text NOT NULL,          -- one sentence, a conclusion, not a topic
  evidence      text NOT NULL,          -- the number behind it, with sample size and period; required for every row
  quote         text,                   -- the participant's own words, for research findings
  implication   text,                   -- what it means for the product
  source_type   text NOT NULL CHECK (source_type IN ('analysis', 'survey', 'interview')),
  source_ref    text NOT NULL,          -- which report, survey wave or session
  confidence    text NOT NULL CHECK (confidence IN ('low', 'medium', 'high')),
  validated_by  text,                   -- reviewer; NULL means not yet approved, so never returned
  validated_at  date,

  -- shared vocabulary with the datamart: this is what lets a finding meet a number
  theme         text NOT NULL,          -- retention | activation | deposit | ...
  segment       text NOT NULL,          -- a dimension value of the datamart, e.g. 'rail=bank', or 'all'
  tags          text[] NOT NULL DEFAULT '{}'
);

CREATE INDEX insight_theme_segment_idx ON insight (theme, segment);
