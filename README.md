# Hi, I'm Trent

**Product Growth & Analytics Lead** in fintech, on P2P Payment and Social Payment products.

- Lead growth data and analytics end to end, with Product, Growth, Marketing and Data Engineering.
- Built the product's data foundation: datamart, daily pipelines, a self-serve semantic layer and dashboards.
- Diagnose funnel, retention and lifecycle; assess feature impact with causal inference and predictive modeling.
- Fan of no-code analytics; passionate about learning AI.

## Two problems I work on

Two things slow down every growth decision: **metrics that do not agree with each other**, and **numbers and user research that never meet**.

![Sequence: every morning the datamart is tested and cubes are pre-computed and checked; research findings are stored after each interview; when someone asks in the app or through an AI assistant, Insight Hub returns the number and the findings that explain it, and the warehouse MCP gives detail on the same tables](assets/question-to-answer.svg)

Read top to bottom. The two red cards are the two problems; the yellow frame and the orange box are where each one is fixed. Steps 1 and 2 happen ahead of time, so step 3 is instant.

## 1 · Metrics synchronization

**Symptom.** The same metric came out differently in different places: active users 1% higher in one report, new users 2 to 3 times higher in another, and about a third of self-serve fields were estimates.

**Root cause.** The metric was not a shared asset. Its logic was copied into every report and query, with no written definition, no owner, and nothing to stop a copy from drifting.

**Tech solution: a semantic layer as code.** A metric is declared once in YAML and compiled to SQL; nobody writes metric SQL by hand.

| Component | Technology | What it does | Code |
|---|---|---|---|
| Metric contract | YAML registry: metrics, dimensions, allowed tables | One entry per metric: definition, expression, filters, additive or not, which dimensions may cut it | [`metrics.yaml`](product-datamart/semantic/metrics.yaml) |
| Compiler | Python, about 80 lines | Turns a metric, a period and dimensions into SQL. Refuses a dimension the metric's table does not support, and refuses to add up a non-additive metric | [`semantic.py`](product-datamart/semantic/semantic.py) |
| Guardrails | SQL checks before execution | SELECT only, registry tables only, partition filter required, no `SELECT *` | [`semantic.py`](product-datamart/semantic/semantic.py) |
| Golden checks | Python + DuckDB locally, BigQuery in production | A definition change must keep every check green before release | [`run_golden.py`](product-datamart/semantic/run_golden.py) |
| Tested model | Layered SQL, orchestrated daily by Airflow | Fixes each raw-data trap once; 12 tests; a mutation check proves the tests can fail | [`model/`](product-datamart/model/) |
| Pre-computed cube | `GROUPING SETS` to JSON, TypeScript lookup | Every dimension combination up to three, in one scan; the app looks up and never sums distinct counts | [`build_cube.py`](insight-hub/examples/cube/build_cube.py) |

**What changed.** One number per question on every surface: monitor view, semantic cube, CRM growth segmentation, forecast, and the warehouse MCP. In production the registry holds 77 metrics. No estimated fields. A failed check keeps yesterday's number instead of publishing a wrong one.

## 2 · Insight centralization: quantitative + qualitative

**Symptom.** A metric could drop while the interview that explained it sat unread in a slide.

**Root cause.** Numbers and research were stored in different tools with no shared vocabulary: nothing said which metric, segment or period a finding was about, so the two could not be joined.

**Tech solution: one store, the same keys as the metric layer, one retrieval path.**

| Component | Technology | What it does | Code |
|---|---|---|---|
| Capture | Direct upload to object storage, ffmpeg split, speech-to-text with speaker separation | A long interview becomes a transcript without hand typing; a draft is saved after each segment | [design](insight-hub/docs/04-user-insight-hub.md) |
| Insight store | Postgres | One row per reviewed finding: statement, quote, evidence, source, confidence, reviewer | [`schema.sql`](insight-hub/examples/insights/schema.sql) |
| Link keys | `metric` and `dims` columns using the metric layer's own names | A finding is attached to a metric and a slice, so it can be matched to a number instead of to a loose topic | [`schema.sql`](insight-hub/examples/insights/schema.sql) |
| Retrieval | Key match first, then token-scored text search with accent folding; weak matches are flagged | Returns the findings for the same metric and slice; never presents a loose match as an explanation; unreviewed findings are never returned | [`search.py`](insight-hub/examples/insights/search.py) |
| One answer | Metric layer + insight store behind one call | The number (what) and the findings (why) together | [`answer.py`](insight-hub/examples/insights/answer.py) |
| Delivery | Web app, and an MCP server whose tools call the same API with the asker's token | Tools include metric lookup, metric trend, insight search, research search, interview Q&A, and proposing an insight for human review | [design](insight-hub/docs/01-architecture.md) |

**What changed.** A business user asks once, in the app or through an AI assistant, and gets the number and the reason together. Every insight points to its evidence.

Status: capture, the store, scored search with weak-match flags and the MCP tools run in production, where findings are matched by topic tags. Matching on metric and dimension keys is the design shown in the example, and the next step in production.

## Terms

| Term | Meaning |
|---|---|
| **Product datamart** | Tested tables rebuilt every day from the payment ledger, user profiles and app events. One table per business question: who is active, who is new or churned, how big an account is. |
| **Insight** | A research finding from an interview or survey, uploaded by the research team and stored with the participant's quote, its source, a confidence level and a reviewer. |

## See it run

All code here is rewritten from scratch on synthetic data. No company code, schema or numbers are included.

| Command | What you see |
|---|---|
| `python product-datamart/run.py` | The model built layer by layer, 12 tests, then the naive query next to the modeled table |
| `python product-datamart/mutation_check.py` | The model broken on purpose five ways, each caught by a named test |
| `python insight-hub/examples/cube/build_cube.py` | A K=3 cube built in one scan, with self-checks, and how much summing would have double counted |
| `python product-datamart/semantic/run_golden.py` | Metrics compiled from YAML, checked against the serving table, with guardrails rejecting unsafe SQL |
| `python insight-hub/examples/insights/answer.py` | One question answered with the number and the matching research findings |

Needs Python 3.10+ and `pip install -r requirements.txt` (DuckDB and PyYAML).

## Stack

`BigQuery SQL` · `Airflow` · `Python` · `TypeScript / React` · `Express` · `Postgres` · `Vercel` · `MCP`

## Experience

| Industry | What I did |
|---|---|
| Fintech | Led product growth and analytics; built the data foundation |
| Ride-hailing | Led CRM and loyalty |
| On-demand logistics | Led CRM; business development strategy, promo budgets and performance forecasts |
| Market research | Consumer insight |

## Education

**Master of Analytics**, Monash University (Australia).
