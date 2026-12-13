# Hi, I'm Trent

**Product Growth & Analytics Lead** at a leading e-wallet in Vietnam, on the P2P Payment and Social Payment products.

- Lead growth data and analytics end to end, with Product, Growth, Marketing and Data Engineering.
- Built the product's data foundation: datamart, daily pipelines, a self-serve semantic layer and dashboards.
- Diagnose funnel, retention and lifecycle; assess feature impact with causal inference and predictive modeling.
- Use AI agents for low-code analytics, data quality monitoring and reporting.

## Case studies in this repository

Both are written up from real work. All code here is rewritten from scratch on synthetic data; no company code, schema or numbers are included.

| Case study | What it shows | Run |
|---|---|---|
| [**Product datamart**](product-datamart/) | Modeling a payments ledger for growth analytics: four layers, a grain contract for every table, six data traps fixed once at the right layer, pipeline design, safe schema changes, governance | `python product-datamart/run.py` builds the model, runs 12 tests and compares a naive query with the modeled table; `mutation_check.py` breaks the model on purpose to prove the tests catch it |
| [**Insight Hub**](insight-hub/) | An internal analytics product: a user-research hub, a semantic cube for self-serve pivots without estimated numbers, and a daily self-checking dashboard | `python insight-hub/examples/cube/build_cube.py` builds a K=3 cube in one scan and self-checks it |

```mermaid
flowchart LR
    subgraph IN["1 · Inputs"]
        direction TB
        Q1[(Quantitative<br/>ledger · profiles · app events)]
        Q2[(Qualitative<br/>interviews · surveys)]
    end
    subgraph BUILD["2 · Build, once a day"]
        DM[Product datamart<br/>core → derived → serving<br/><i>tests · SQL linter · quality gate</i>]
    end
    subgraph USE["3 · Use, one purpose each"]
        direction TB
        subgraph HUB["Insight Hub (one web app)"]
            direction TB
            D1[Dashboard<br/>monitor performance]
            D2[Cube space<br/>explore with self-serve pivots]
            D3[Research hub<br/>understand users]
        end
        O1[Chat reports<br/>get a daily digest]
        O2[CRM segments<br/>act on users]
        O3[MAU forecast<br/>plan and track KPI]
    end
    Q1 --> DM
    DM --> D1
    DM --> D2
    Q2 --> D3
    DM --> O1
    DM --> O2
    DM --> O3
```

Read left to right. Every input goes to exactly one place, and every output serves one purpose. The **Product datamart** case study covers step 2; the **Insight Hub** case study covers the three boxes inside the app.

Requirements for the examples: Python 3.10+ and `pip install -r requirements.txt` (only DuckDB). The TypeScript example runs on Node 22+ with `--experimental-strip-types`.

## Other work

| Project | What it is |
|---|---|
| **MAU forecasting and KPI tracking** | The model the growth team uses mid-month: tracks KPI attainment, splits budget across growth tactics, lets the team re-forecast on their own |
| **Analytics workspace tooling** | Guardrails that keep analysis consistent: a rule registry with stable IDs, a fact table with source and date, a SQL linter with regression tests, pre-deploy checks |

## Timeline

The work behind these case studies ran from mid-2026 to the end of 2026. The case studies in this repository were written up in December 2026 to bring it together in one place.

| When | Milestone |
|---|---|
| Jul 2026 | First deploy of Insight Hub: research hub and survey tools |
| Aug 2026 | Product dashboard live with daily auto-refresh; cube design chosen over estimated numbers; five-tab dashboard structure fixed; automated QA of the app |
| Sep 2026 | Data flow documented; dashboard ported to a BI tool as a second surface |
| Oct 2026 | Core datamart rebuilt as layered model (entity, lifecycle, events); full-app QC; current production release of Insight Hub |
| Nov 2026 | Naming convention and column renames across the model; pipeline regrouped by cluster; SQL linter with regression tests; schema docs generated from code |
| Dec 2026 | Definition and context registry; this write-up |

## How I work

- **One number per question.** Definitions live in one layer, are tested, and every consumer reads the same table.
- **Fix data traps once, low in the stack.** Identity resolution, duplicates and status meaning are settled in core so no analyst has to remember them.
- **Prove it before it ships.** Grain tests, reconciliation to an independent source, a SQL linter with regression tests, and a quality gate that stops a deploy instead of showing a wrong number.
- **Challenge the hypothesis before proving it**, and keep output tables close to the data so patterns show before conclusions.

## Stack

`BigQuery SQL` · `Airflow` · `Python` · `TypeScript / React` · `Express` · `Postgres` · `Vercel` · `MCP`

## Experience

| When | Role | Where |
|---|---|---|
| Mar 2026 – now | Lead, Product Growth & Analytics | Leading e-wallet, Vietnam |
| Apr 2025 – Oct 2025 | CRM & Loyalty Team Lead | BE Group |
| Jul 2023 – Apr 2025 | CRM Team Leader | Ahamove |
| Jun 2022 – Jul 2023 | Business Development Strategy Specialist | Ahamove |
| Feb 2021 – Feb 2022 | Consumer Insight | NielsenIQ |

## Education

**Master of Analytics**, Monash University (Australia).
