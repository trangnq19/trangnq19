# Hi, I'm Trạng

**Growth Analytics Lead** at a leading e-wallet in Vietnam, also wearing the Data Engineer hat.
I own the growth analytics layer of the P2P Payment and Social Payment products: user growth, acquisition funnel, activation, retention cohorts and lifecycle segments. I also build the pipelines and data products behind that analysis.

> 🇻🇳 Mình lead mảng growth analytics cho nhóm sản phẩm P2P Payment và Social Payment, tự dựng pipeline và sản phẩm dữ liệu phục vụ phân tích.

## What I build

| Project | What it is | Highlights |
|---|---|---|
| **Product data pipeline and datamart** | The daily pipeline and layered data model behind growth analytics | About 75 tables in 7 clusters · one grain per table · identity resolution and status rules fixed once in the core layer · partition-first, read-once query design |
| **Insight Zoo** | Internal data product: user insight hub, semantic cube space for self-serve analytics, daily product dashboard | Pre-computed cubes (`GROUPING SETS`, additive vs non-additive measures) · HyperLogLog for distinct counts over any date range · quality gate before every auto-deploy · React + Express + Postgres on Vercel · MCP access with the asker's own permissions |
| **MAU forecasting and KPI tracking** | The model the growth team uses mid-month | Tracks KPI attainment, splits budget across growth tactics, lets the team re-forecast on their own |
| **Analytics workspace tooling** | Guardrails that keep analysis consistent | Rule registry with stable IDs · fact table with source and date · SQL linter with regression tests · pre-deploy checks |
| **[Analytics engineering portfolio](https://github.com/trangnq19/analytics-engineering-portfolio)** | Public write-up of the first two projects, with runnable examples on synthetic data | [Product datamart](https://github.com/trangnq19/analytics-engineering-portfolio/tree/main/product-datamart): 12 tests plus a mutation check · [Insight Zoo](https://github.com/trangnq19/analytics-engineering-portfolio/tree/main/insight-zoo): a K=3 cube built in one scan |

## How I work

- Challenge the hypothesis before proving it; separate correlation from causation.
- Keep output tables close to raw data so patterns show before conclusions.
- Every number reconciles to an independent source before it reaches a deck.

## Stack

`BigQuery SQL` · `Airflow` · `Python` · `TypeScript / React` · `Express` · `Postgres` · `Vercel` · `MCP`

## Education

**Master of Business Analytics**, Monash University (Australia).
