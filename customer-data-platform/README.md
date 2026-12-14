# Customer data platform and lifecycle journeys for an on-demand delivery app

At an on-demand logistics company I led CRM on a project that replaced hand-built user lists with an in-house customer data platform (CDP). We built a CDP datamart in the warehouse, pushed one profile per user to an engagement platform (Insider) every day, and ran lifecycle journeys from those profiles instead of from one-off SQL.

This folder explains how that was designed and why. The [`model/`](model/) folder is a small, runnable re-creation on synthetic data, with the same layers, the same traps and the same tests. No production code, schema or data is included.

## The problem

The warehouse had the data. The way it reached users did not scale:

| Pain | What it looked like |
|---|---|
| Every audience was a new SQL query | A business analyst wrote SQL on raw tables for each campaign, then pasted the user list into the admin portal as a **tag** |
| Tags were static and piled up | A tag never refreshed when a user's behavior changed, and one-off tags piled up into a list nobody could manage |
| No shared definitions | "New user" or "churning user" meant something slightly different in every team's query |
| Touchpoint data sat unused | App events and support tickets were synced raw and never modeled, so nobody could target on them |
| Campaigns, not journeys | Notifications and pop-ups were planned one at a time, with no follow-up when the user did or did not act |
| Vouchers followed the calendar | Discounts went out around peak seasons instead of at the moment a user needed a nudge |

## The design in one picture

![Before: app to warehouse to SQL to static tag to engagement tool. After: warehouse to CDP datamart, daily upsert to Insider, dynamic and static segments, 15 lifecycle journeys and the admin portal. Bottom: how the datamart is built from sources, groups and models](assets/architecture.svg)

**Rule of the design:** an attribute is defined once, in the datamart, and every audience is a rule on attributes. Nobody builds a user list by hand any more.

Three decisions carry most of the weight:

1. **Build the data, rent the interface.** A full CDP needs a UI, an identity service and a backend. We built only the datamart and used the engagement platform as the CDP's UI: profile lookup, segment builder, journey builder and reporting.
2. **Push profiles, not lists.** The datamart sends a daily delta of changed profiles through the platform's upsert API. Segments become rules the platform re-evaluates every day, so an audience is never stale.
3. **Two ways in, one profile.** Warehouse data arrives by API; app behavior arrives through the platform's SDK from the moment of install. Both land on the same profile, and an anonymous install is merged into the user when they sign up.

## What changed

| Before | After |
|---|---|
| One SQL query and one static tag per campaign | Segments are saved rules on shared attributes, refreshed daily |
| Each team's own definition of a user state | 27 attributes in one registry, with a lifecycle stage every journey starts from |
| App events and support tickets unused | Grouped into experience and feedback attributes, usable in any rule |
| One-off notifications | 15 lifecycle journeys designed across 7 customer stages, each with follow-up steps |
| Vouchers tied to the calendar | Vouchers tied to behavior, for example a one-hour code when a business user leaves the booking flow |
| No shared rules for in-app messages | Three-team approval, a D-2 / D-1 lead time and a cap of 2 to 3 notifications per user per day |
| No view of what happened on the platform | A reverse pipeline, the next step after launch, brings platform data back to the warehouse for reporting and reconciliation |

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
