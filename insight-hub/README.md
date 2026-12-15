# Insight Hub: a case study in building an internal analytics product

Insight Hub is an internal data product I designed and built end to end while leading product growth and analytics for Social Payment products at a fintech company. It puts three things in one place:

1. **User Insight Hub**: interviews, surveys and research findings, stored as structured, citable insights.
2. **Semantic Cube Space**: drag-and-drop pivoting for product and growth teams, served from pre-computed cubes, with no estimated numbers. Its full technical write-up is a project of its own: **[Analytics Space](../analytics-space/)**.
3. **Product Dashboard**: a daily, self-refreshing performance dashboard with comparable time windows and a quality gate in front of every deploy.

This folder is a write-up of the architecture and the core mechanisms. It contains **no production code and no company data**. Every number in it is synthetic, and every code sample was rewritten from scratch against a made-up schema so the ideas can be run and inspected.

## The problem

| Area | Before | Why it hurt |
|---|---|---|
| User research | Interviews transcribed by hand; findings lived in slides and notes | Hours per interview; findings could not be searched or traced back to a source |
| Self-serve analytics | A pivot tool where only part of the fields were real; the rest were derived with fixed ratios | Numbers looked precise but were estimates; teams made decisions on them |
| Performance reporting | Numbers spread across sheets and ad-hoc queries, refreshed manually | Two places gave two numbers; a half month was compared to a full month |

## The approach in one diagram

![Architecture: warehouse, morning generators with a quality gate, web app, research inputs and LLM access](assets/architecture.svg)

The key decision: **viewers never query the warehouse.** All numbers are computed once each morning, checked, and shipped with the app as static data. A filter click is a lookup, not a query.

## Linking numbers and research

Numbers say what happened and research says why, but most teams keep them in different tools, so a drop in a metric and the interview that explains it never meet.

Insight Hub joins them in a plain way. Findings from analysis and findings from research are stored as the same kind of record, each with its evidence, source, confidence and reviewer. Research is cut by the same segments as the datamart, so a finding and a number about the same group end up next to each other. And a few written rules send each question to the right place: a figure to the metric layer, a "why" to research, "what do we know" to the reviewed insights. Interviews stay the source; insights are the distilled version.

People reach it through the web app or through an AI assistant over MCP. The company's data warehouse MCP covers live and company-wide numbers, and Insight Hub covers the why. There is a small runnable version in [`examples/insights/`](examples/insights/).

![Sequence from a question to a trusted answer](../assets/question-to-answer.svg)

## What changed

| Area | Before | After |
|---|---|---|
| User research | Hand transcription; findings in slides | Automated, speaker-separated transcripts; every insight stored with quote, source, confidence and reviewer |
| Self-serve analytics | About a third of fields estimated from fixed ratios | No estimates: a cell is exact or says "no number"; one warehouse scan per cube; pivots answered by lookup |
| Performance reporting | Manual refresh; half month against full month | Refreshed every morning with zero manual steps; same-day-count windows; a failed check stops the deploy |

## Read the case study

| # | Document | What you will find |
|---|---|---|
| 1 | [Architecture](docs/01-architecture.md) | Components, request flow, auth and data protection, deploy |
| 2 | [Semantic cube](docs/02-semantic-cube.md) | Why distinct counts break pivots, `GROUPING SETS` with a K-dimension cap, additive vs non-additive measures, lookup rules |
| 3 | [Dashboard generator](docs/03-dashboard-generator.md) | Comparable windows, a shared cutoff date, first-touch assignment, HyperLogLog for any date range |
| 4 | [User Insight Hub](docs/04-user-insight-hub.md) | Long-audio transcription under serverless limits, a structured insight record, permission-aware MCP access |
| 5 | [Data model](../product-datamart/) | The datamart the generators read from has its own case study |
| 6 | [Quality gates](docs/06-quality-gates.md) | What is checked before anything reaches a viewer, and the silent failures that motivated each check |
| 7 | [Decisions and trade-offs](docs/07-decisions.md) | What was chosen, what was rejected, and what it costs |

## Run the examples

The examples use DuckDB so they run on a laptop without a warehouse.

```bash
pip install duckdb
python insight-hub/examples/data/make_sample.py          # writes examples/data/txn.csv (synthetic)
python insight-hub/examples/cube/build_cube.py           # builds a K=3 cube and runs its self-checks
```

| Example | Shows |
|---|---|
| [`examples/cube/build_cube.py`](examples/cube/build_cube.py) | One query computes every dimension combination up to K; output cube with self-checks |
| [`examples/cube/cubeLookup.ts`](examples/cube/cubeLookup.ts) | How the front end reads a cube without ever adding up distinct counts |
| [`examples/sql/comparable_windows.sql`](examples/sql/comparable_windows.sql) | Same-day-count windows (D1–7, D1–14, D1–21, MTD, full month) |
| [`examples/sql/hll_any_range.sql`](examples/sql/hll_any_range.sql) | Daily HyperLogLog sketches merged for any date range |
| [`examples/sql/first_touch.sql`](examples/sql/first_touch.sql) | Assigning each user to one bucket per month, cheaply |

## Stack

BigQuery SQL · Python · Airflow · React + TypeScript (Vite) · Express · Postgres (Supabase) · object storage · Vercel · Model Context Protocol
