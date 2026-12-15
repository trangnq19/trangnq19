# Customer data platform: from hand-built user lists to lifecycle journeys

At [Ahamove](https://www.ahamove.com/), an on-demand delivery company in Vietnam serving individuals and small and medium businesses (SMEs), growth came from nudging people inside the app: a push, a pop-up or a voucher at the right moment. I led CRM on the project that rebuilt how those nudges find their audience. This page walks through why it was needed, what we set out to improve, what we built and what came out of it.

The [`model/`](model/) folder is a small, runnable re-creation on synthetic data. No production code, schema or data is included.

## 1 · Why this was needed

Business development and marketing grow orders mostly through in-app messages and discount codes. Every one of those messages needs an audience: "business users who started a booking and left", "people who use instant delivery but never tried bulky".

Each audience was made by hand. An analyst wrote a fresh SQL query on raw warehouse tables, exported the user IDs and pasted them into the admin portal as a **tag**. The engagement tool then sent the message to that tag. That worked for a handful of campaigns and broke as the number grew:

- **Slow.** Every new campaign waited for a new query.
- **Stale.** A tag was a frozen list. A user who placed an order an hour later could still get the "come back" message.
- **Inconsistent.** "New user" or "churning user" meant something slightly different in each team's query, so two campaigns could target the same person with opposite messages.
- **Blind to behavior.** App events and support tickets were synced raw and never modeled, so nobody could target "reached checkout and left" or "complained last week".
- **Expensive.** Without a reliable signal of who needed a push, vouchers went out in waves around peak seasons, to everyone in a tag.

The moment to fix it came with a platform change: the company was replacing its engagement tool (MoEngage) with Insider, whose segment builder can target on attributes directly. That made it possible to rebuild how audiences are made instead of carrying the tags over.

## 2 · What we set out to optimize

| Goal | Before | After |
|---|---|---|
| Time to build an audience | A new SQL query and a tag per campaign | A saved rule on shared attributes, built on the platform without SQL |
| Freshness of an audience | Frozen when the tag was made | Re-evaluated every day as profiles change |
| One definition per user state | Each team's own query | 27 attributes in one registry, plus one lifecycle stage every journey starts from |
| Voucher spend | Broad waves around peak seasons | Codes tied to a moment, for example a one-hour code when a business user leaves the booking flow |
| Message load per user | Every team sends what it likes | Three-team approval and a cap of 2 to 3 pushes per user per day |
| Follow-up | One message, then nothing | Journeys that check what the user did and decide the next step or the exit |

## 3 · The solution

![Before: app to warehouse to SQL to static tag to engagement tool. After: warehouse to CDP datamart, daily upsert to Insider, dynamic and static segments, 15 lifecycle journeys and the admin portal. Bottom: how the datamart is built from sources, groups and models](assets/architecture.svg)

A full customer data platform (CDP) is a product of its own: a profile store, an identity service, a segment and journey interface. We did not have the team to build one. So the solution split the job in two.

**We built the data. We rented the interface.** The warehouse already held every source, so we built a **CDP datamart** there: one profile per user, with attributes grouped as basic, system, transaction, experience and feedback data, all computed the same way every day. Insider became the CDP's interface: business owners look up a profile, build a segment and design a journey there, without SQL.

How it runs every day:

1. The datamart rebuilds every profile as of yesterday.
2. It compares the result with the day before and sends only the profiles that changed to Insider through its upsert API.
3. Insider's SDK in the app adds behavior from the moment of install, before an account exists. When the person signs up, the anonymous profile is merged into the user.
4. Segments are saved rules on those attributes, so Insider re-evaluates them as profiles change. The admin portal reads the same segments to hand out vouchers, so nobody makes a tag.
5. Fifteen lifecycle journeys start from those segments: install to sign-up, first orders, cross-sell to other services, subscription, and a declining-orders journey that acts before the user uninstalls.
6. A reverse pipeline, the next step after launch, brings what Insider sent back to the warehouse, so journey results sit next to orders in the same reports.

The technical design, the traps in the data and the tests that keep them fixed are in **[CDP datamart](docs/01-cdp-datamart.md)**.

## 4 · Results

### Published impact

Insider, the engagement platform, published the results as a case study: **[How Ahamove achieved a 10x CR increase and 6,500 incremental orders in two weeks](https://insiderone.com/case-studies/ahamove/)**. Both stories run on the pieces described above: segments fed by the datamart through the upsert API, and journeys on push and in-app messages.

| Story | What was done | Published result |
|---|---|---|
| Limited-time promotions | Segments updated through the upsert API; a journey of push and in-app messages reminding each user of the voucher codes available to them during the promotion | **10× uplift in CR** · **6,500 incremental orders in two weeks** |
| Declining SME customers | SME segments built on orders in the current month and vouchers used; push with advanced voucher templates in a journey; A/B tested to measure uplift | **2× push CTR** · **1,200 orders recovered in one month** · **30% churn recovery rate** · **2% uplift in overall CR** |

The second story is the declining-orders journey in [lifecycle architects](docs/02-lifecycle-architects.md), and its test design is in [journeys and experiments](docs/03-journeys-and-experiments.md). Figures are as published by the vendor.

### What the project delivered

- **The daily pipeline from warehouse to Insider ran in production**, and segments built on the platform replaced hand-made tags for in-app messages and vouchers.
- **One attribute registry** that marketing, business development and CRM target on, instead of one query per team.
- **15 lifecycle journeys** designed across 7 customer stages, each with an entry rule, follow-up steps and an exit; some went live first and the rest waited for the data they needed.
- **One process for in-app messages:** three approvers, a 2-day lead time for pushes and 1 day for pop-ups, and a daily cap per user.
- **A way to measure what a nudge is worth.** The declining-orders journey was tested as a 2×2 (message or not, discount or not) on 440 users, so the effect of the message and of the voucher could be read separately instead of being credited together. The design is in [journeys and experiments](docs/03-journeys-and-experiments.md).

## Run it

```bash
pip install duckdb pyyaml
python customer-data-platform/run.py
```

It generates synthetic raw tables that contain the traps, builds the profile for two consecutive days, runs the tests, and prints the daily upsert and the segment sizes:

```text
  pass  attribute_registry_matches_table
  pass  no_future_rows
  pass  orders_reconcile_to_raw
  pass  upsert_sends_only_changes
  ...

daily upsert to the engagement platform
  identify                8     <- installs that signed up today, merged into a user
  insert                 16     <- new installs
  update                301
  unchanged, not sent  2,675

orders in the last 30 days: naive query on the raw log vs the profile
              orders             gsv
  naive        3,478     190,958,000   <- status rows, cancelled orders and rows after the snapshot
  model        1,420      78,426,000
```

## Do the tests actually test anything?

```bash
python customer-data-platform/mutation_check.py
```

The script undoes one fix at a time and checks that a named test fails:

| Mutation | Caught by |
|---|---|
| Count cancelled orders as completed | `orders_reconcile_to_raw` |
| Read orders after the snapshot date | `no_future_rows` |
| Keep tickets synced twice | `tickets_counted_once` |
| Treat a later sign-up as already known | `no_future_rows` |
| Send the whole table every day | `upsert_sends_only_changes` |

## Read more

| # | Document | Covers |
|---|---|---|
| 1 | [CDP datamart](docs/01-cdp-datamart.md) | Layers, identity, the attribute registry, snapshots, the daily upsert, the reverse pipeline and the traps |
| 2 | [Lifecycle architects](docs/02-lifecycle-architects.md) | The persona, stage and treatment framework and the 15 journeys |
| 3 | [Journeys and experiments](docs/03-journeys-and-experiments.md) | Step-by-step logic of the main journeys and a 2×2 test that separates the message from the discount |
| 4 | [Engagement governance](docs/04-engagement-governance.md) | Who approves in-app messages, lead times, frequency caps and content rules |
