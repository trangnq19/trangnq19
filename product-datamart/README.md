# Product datamart: modeling a payments ledger for growth analytics

I designed and maintain the datamart behind growth analytics for P2P Payment and Social Payment products at a fintech company: about 75 tables in 7 clusters, built daily by one orchestrated pipeline from raw ledger, profile and app-event tables. It feeds dashboards, a self-serve cube tool, chat reports, CRM segments and a monthly-active-user forecast.

This folder explains how that model is designed and why. The [`model/`](model/) folder is a small, runnable re-creation on synthetic data, with the same layers, the same traps and the same tests. No production code or data is included.

## The problem

Raw payment ledgers answer "what happened to this transaction". Growth analytics asks "how many people did something, and what happened to them next". Between the two sit traps that return a wrong number without any error:

| Trap | Symptom |
|---|---|
| The person's ID sits in a different column for one transaction type | That type silently disappears from user counts |
| A split transfer is stored as one parent row plus its children | Volume counted twice |
| A status column changed meaning at some date | A filter that is right today returns nothing for the earlier period |
| Placeholder IDs such as `'0'` | Thousands of rows merge into one fake user |
| Membership is a snapshot of today | Past account sizes are computed with today's members |
| Distinct counts summed across groups | Totals inflated by overlap |

When every analyst handles these in their own query, every query gives a different number.

## The design in one picture

```mermaid
flowchart LR
    R[(raw<br/>source-owned)] --> C[core<br/>one row per real-world thing<br/>every trap resolved once]
    C --> D[derived<br/>behavior over time<br/>user-month · lifecycle · account-month]
    D --> S[serving<br/>wide tables, no new logic]
    S --> U1[dashboards] & U2[cube tool] & U3[chat reports] & U4[CRM segments] & U5[forecast]
```

**Rule of the model:** each trap is fixed exactly once, in the lowest layer that can fix it. Nothing above that layer is allowed to know the trap existed.

## What changed

| Before | After |
|---|---|
| Each analyst handled the traps in their own query; totals differed between reports | Each trap fixed once in the core layer; one table per question, reconciled to an independent count |
| "New user" re-computed locally, overstating new users 2 to 3 times | One lifecycle table; a linter rule blocks local re-computation |
| Overlapping groups summed, inflating active users by about 1% | Totals always computed directly, never summed from groups |
| A heavy per-user assignment step ran over 30 minutes | Under 5 minutes, by keeping one value per group instead of sorting every row |
| Schema changes broke readers without an error | Grain tests, reconciliation tests and a five-question review on every upstream change |

## Run it

```bash
pip install duckdb
python product-datamart/run.py
```

It generates synthetic raw tables that contain the traps, builds the layers, runs twelve tests and prints the monthly KPI table. It ends by comparing a naive query on the raw ledger with the modeled table:

```text
naive query on raw vs modeled table
  month       naive  modeled
  2025-01        0      511     <- status meant something else before March
  2025-02        0      420
  2025-03      427      488     <- bank top-ups have no user_id
  ...
```

## Do the tests actually test anything?

```bash
python product-datamart/mutation_check.py
```

A suite that always passes proves little. This script breaks the model on purpose, one trap at a time, and checks that a named test fails:

| Mutation | Caught by |
|---|---|
| Keep placeholder ids | `no_placeholder_person` |
| Read the person from `user_id` only | `bank_deposits_have_person` |
| Keep split parents | `amount_reconciles_to_raw` |
| Filter status the way it works today | `kpi_matches_direct_count` |
| Mislabel retained users | `churn_matches_previous_month` |

## Read more

| # | Document | Covers |
|---|---|---|
| 1 | [Layers and grain](docs/01-layers-and-grain.md) | The four layers, seven clusters, and the grain contract every table must state |
| 2 | [Identity and traps](docs/02-identity-and-traps.md) | How each trap is detected, fixed and tested |
| 3 | [Conventions](docs/03-conventions.md) | Naming, query rules, retention, cost |
| 4 | [Pipeline](docs/04-pipeline.md) | Task groups, dependencies, waiting for late sources, backfill |
| 5 | [Schema changes](docs/05-schema-migration.md) | Renaming a partition column, renaming a live table, recovering a dropped one |
| 6 | [Governance](docs/06-governance.md) | Definition contract, assertions, generated schema docs, linting before deploy |

| Model file | Layer | Grain |
|---|---|---|
| [`core/01_account.sql`](model/core/01_account.sql) | core | account |
| [`core/02_membership.sql`](model/core/02_membership.sql) | core | account × person, today |
| [`core/03_txn_fact.sql`](model/core/03_txn_fact.sql) | core | transaction (child rows only) |
| [`derived/01_user_month.sql`](model/derived/01_user_month.sql) | derived | person × active month |
| [`derived/02_lifecycle.sql`](model/derived/02_lifecycle.sql) | derived | person × month, labeled |
| [`derived/03_account_month.sql`](model/derived/03_account_month.sql) | derived | account × active month, sized by behavior |
| [`serving/01_kpi_monthly.sql`](model/serving/01_kpi_monthly.sql) | serving | month |
