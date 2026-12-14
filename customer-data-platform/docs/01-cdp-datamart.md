# 1. CDP datamart

The datamart is the part we built ourselves. Everything a journey can target is an attribute here, computed once in the warehouse, and the engagement platform only stores and evaluates it.

## Why a datamart and not a platform

A complete CDP is four things: a store of unified profiles, an identity service that merges devices and accounts, a segment and journey interface, and the pipes between them. Building all four would have taken engineering capacity the company did not have for this. The warehouse already held every source, and the engagement platform already had an interface, an identity merge for app installs and a journey builder.

So the split was:

| Part | Built or bought | Why |
|---|---|---|
| Sources and warehouse | Existing | Backend, attribution, help desks and app events were already landing there |
| Grouping and modeling | **Built** (datamart) | Business definitions must live where analysts can test them |
| Profile store, segment builder, journeys | Bought (Insider) | Business owners need a UI; building one was not the bottleneck |
| Identity merge on install | Bought (SDK) | The SDK sees the device before any account exists |
| Reverse pipeline | **Built** (after launch) | Without it the warehouse cannot see what the platform did |

## Four layers

| Layer | Grain | Does | Must not |
|---|---|---|---|
| raw | As the source sends it | Land data from backend, attribution, help desks and app events | Be read by anything but core |
| core | One row per real thing: device, order, ticket | Resolve identity, keep the latest status, remove duplicates | Aggregate over time |
| attributes | One row per profile per snapshot date | Window, aggregate, label, assign a lifecycle stage | Re-read raw; know about any one campaign |
| sync | One row per changed profile | Compare today with yesterday and emit insert, identify or update | Add business logic |

Segments are not a layer in the warehouse. They are rules saved on the platform, written against attributes. The [`segments/`](../model/segments/) folder holds their SQL equivalents only so the model can print their sizes.

## Grouping the data

Before modeling, every raw field is assigned to one of five groups. The group decides who owns the field and how fresh it must be.

| Group | Examples | Source |
|---|---|---|
| Basic | city, user type, sign-up source | Backend |
| System | user ID, install and sign-up dates, push opt-in, last active date | Backend, SDK |
| Transaction | orders and order value by window, last order by service line | Order log |
| Experience | screens reached, booking abandoned, delivery SLA | App events |
| Feedback | tickets opened, satisfaction score | Help desks |

Two more groups came from the product: **subscription** (status and end date of a delivery pack) and **lifecycle** (the stage every journey starts from).

## Identity: one profile across install and sign-up

A person exists before they have an account. The SDK sees the install; the backend only sees the sign-up.

| Moment | Profile key | Who creates it |
|---|---|---|
| App installed, no account | `anon:<device_id>` | SDK |
| Account created | `uuid` | Backend, through the upsert |
| Same person, both keys | Merged into `uuid` | Upsert action `identify` |

The device ID is the only key that survives sign-up, so the daily comparison joins today and yesterday on the device, not on the profile key. When yesterday's profile had no `uuid` and today's has one, the row is sent as `identify` with the old anonymous key, and the platform folds the anonymous history into the user.

The **monthly first-party users** (profiles fed by the upsert) and **monthly tracked app users** (profiles seen by the SDK) are counted separately on the platform; most people are both.

## The attribute registry

[`attributes.yaml`](../model/attributes.yaml) lists every attribute with its group, its kind (identifier or attribute), the type the platform stores and its meaning. It is the contract between the datamart and the platform:

- An attribute that is in the table but not in the registry is not sent.
- An attribute in the registry but missing from the table fails the build.
- A deprecated attribute is struck from the registry first, then from the platform, so no saved segment silently loses a field.

```text
  pass  attribute_registry_matches_table
```

## Snapshots, not "now"

Every attribute is computed as of a snapshot date and nothing after it. Windows are anchored to the snapshot, not to the time the job runs:

```sql
COUNT(*) FILTER (WHERE is_completed AND created_at >= cutoff - INTERVAL 30 DAY) AS order_count_30d
```

with `cutoff` = snapshot date + 1 day, and every source filtered to rows before `cutoff`. That makes a backfill give the same answer as the original run, and it makes yesterday's profile reproducible, which the delta depends on. A sign-up that happened after the snapshot is not yet a sign-up: the profile stays anonymous for that date.

## Lifecycle stage

One attribute every journey starts from, assigned in a fixed order so each profile lands in exactly one stage:

| Order | Stage | Rule |
|---|---|---|
| 1 | install_no_signup | No account |
| 2 | lead | Account, no completed order |
| 3 | long_inactive | Last order more than 60 days ago |
| 4 | recent_inactive | Last order 31 to 60 days ago |
| 5 | onboarding | First order in the last 30 days |
| 6 | declining | Orders in the last 30 days at most 90% of the 30 days before |
| 7 | active | Everyone else |

## The daily upsert

Sending every profile every day is slow and rewrites every profile on the platform even when nothing changed. The sync layer sends only what changed:

| Action | When | Count in the synthetic run |
|---|---|---|
| insert | Device not seen yesterday | 16 |
| identify | Yesterday anonymous, today signed up | 8 |
| update | Any attribute differs from yesterday | 301 |
| not sent | Identical to yesterday | 2,675 |

Rolling windows make some profiles change without any new activity: an order slides out of the 7-day window. That is expected; the delta is still about a tenth of the table.

## The reverse pipeline

The platform produces data the warehouse never sees otherwise: which profile entered which journey, which message was delivered, opened or ignored. The next step after launch was a pipeline that brings those events back to the warehouse, for three uses:

1. **Reporting** journey performance next to orders, in the same BI tool as every other metric.
2. **Reconciliation**: profile counts and segment sizes on the platform are checked against the datamart.
3. **Monitoring** of platform operations, such as volume sent per day against the frequency cap.

## Traps and their tests

| Trap | Symptom | Fixed in | Test |
|---|---|---|---|
| The order log has one row per status change | Orders counted two or more times | core: keep the latest status per order | `orders_reconcile_to_raw` |
| Cancelled orders sit next to completed ones | Order value inflated | core: `is_completed` from the latest status | `orders_reconcile_to_raw` |
| Rows after the snapshot exist during a backfill | Yesterday's profile changes when re-run | attributes: every source cut at `cutoff` | `no_future_rows` |
| An install has no user ID until sign-up | Anonymous users vanish from targeting | core: one row per device; profile key falls back to the device | `no_device_lost` |
| A later sign-up looks known too early | Merge sent on the wrong day | attributes: sign-up fields masked before their date | `no_future_rows`, `identify_keeps_device` |
| Tickets synced from two help desks arrive twice | Feedback counts doubled | core: one row per ticket | `tickets_counted_once` |
| A full reload every day | Every profile rewritten, changed or not | sync: compare with yesterday | `upsert_sends_only_changes` |

The naive query on the raw log, with none of these fixes, reports 3,478 orders in 30 days where the model reports 1,420.
