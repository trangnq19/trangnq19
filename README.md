# Hi, I'm Trent

**Product Growth & Analytics Lead** in fintech, on P2P Payment and Social Payment products.

I make product numbers something a business team can trust and use without waiting for an analyst. This page shows four problems I ran into, what I built for each, and what got better.

## The problem space

Growth decisions were slowed down by four things, none of which raised an error:

| # | Problem | Why it mattered |
|---|---|---|
| 1 | **Two places, two numbers.** Every analyst handled the raw ledger's quirks in their own query. | Summing overlapping groups inflated active users by about 1%. A re-computed "new user" flag overstated new users 2 to 3 times. Meetings went to reconciling, not deciding. |
| 2 | **Self-serve numbers were partly estimates.** About a third of the pivot fields were derived from fixed ratios; two of three products had no real numbers at all. | Teams acted on figures that looked exact and were not. |
| 3 | **Reports were refreshed by hand and compared unlike periods.** A half month was set against a full month. | A growing month could read as a steep drop. The freshest number depended on who had time to rerun it. |
| 4 | **User research was not reusable.** Interviews were transcribed by hand; findings sat in slides with no source. | Slow to produce, impossible to search, and the same questions were researched again. |

## What I built, and what changed

| # | Solution | Before → after |
|---|---|---|
| 1 | **[Product datamart](product-datamart/)**: a layered model where each data trap is fixed once, each table has one stated grain, and each metric has one tested definition. | Many private queries → one table per question, reconciled to an independent count. In the demo, a naive query on the raw ledger misses 12% of users and two whole months; the model does not. A heavy assignment step went from over 30 minutes to under 5. |
| 2 | **[Semantic analytics cube](insight-hub/docs/02-semantic-cube.md)**: every combination of up to three dimensions is computed in the warehouse in one scan; the app only looks numbers up and never adds distinct counts. | Estimated fields: about a third → none. A cell is exact or says "no number". One scan instead of one query per combination; a pivot is a dictionary lookup. |
| 3 | **[Monitor view](insight-hub/docs/03-dashboard-generator.md)**: generators run every morning, cut every month at the same day count, and pass a five-layer quality gate before deploy. | Manual reruns → zero manual steps. Like-for-like windows by default. A failed check stops the release, so viewers see yesterday's number, not a wrong one. |
| 4 | **[Qualitative insight dictionary](insight-hub/docs/04-user-insight-hub.md)**: long audio is transcribed with speakers separated; each finding is stored with its quote, source, confidence and reviewer. | Hand transcription → an automated transcript per interview. Findings in slides → a searchable library where every insight points to its evidence. |

The same model also feeds CRM growth segmentation and a monthly-active-user forecast the growth team uses to track targets mid-month. Built between July and December 2026.

## How the pieces fit

![Inputs, product datamart, and the three uses: monitor view, CRM growth segmentation, Insight Hub with the semantic cube and the qualitative insight dictionary](assets/overview.svg)

## See it run

All code here is rewritten from scratch on synthetic data. No company code, schema or numbers are included.

| Command | What you see |
|---|---|
| `python product-datamart/run.py` | The model built layer by layer, 12 tests, then the naive query next to the modeled table |
| `python product-datamart/mutation_check.py` | The model broken on purpose five ways, each caught by a named test |
| `python insight-hub/examples/cube/build_cube.py` | A K=3 cube built in one scan, with self-checks, and how much summing would have double counted |

Needs Python 3.10+ and `pip install -r requirements.txt` (only DuckDB).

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
