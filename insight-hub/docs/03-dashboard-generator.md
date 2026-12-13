# 3. Dashboard generator

A daily job that turns warehouse tables into the numbers behind a multi-tab performance dashboard. Each step below exists because the step before it broke something.

## Step 0. Query on page load

Fails for three reasons: viewers would need warehouse access, every page view scans tens of gigabytes, and every analyst writing their own query produces their own number.

## Step 1. Compute once each morning, ship as files

Python generators run the SQL each morning and write the results as typed data files that ship with the app. One place computes each number, so everyone sees the same one.

**New problem:** pre-computing means knowing in advance what viewers will filter on.

## Step 2. Pre-compute every filter combination

The dashboard's filters are finite: time window × month × a size bucket × a program flag. The generator computes each combination; the UI picks the cell matching the active filters. With a few hundred cells per metric this stays at a few megabytes.

## Step 3. Compare like with like: same-day-count windows

On the 16th, the current month has 16 days of data and last month has 30.

> Example (synthetic): current month to the 16th = 1.20M users; last month in full = 1.60M → **−25%**, which looks like a collapse. Last month to the 16th = 1.15M → the honest comparison is **+4%**.

Every month is cut at the same day count. The generator produces five windows per month:

| Window | Days | Available for the current month |
|---|---|---|
| D1–7 | 1–7 | from day 7 |
| D1–14 | 1–14 | from day 14 |
| D1–21 | 1–21 | from day 21 |
| MTD | 1 → cutoff | always |
| Full month | whole month | only once the month has closed |

A window the current month has not reached is shown as unavailable instead of as a partial number.

The windows do not need five distinct counts. A user is active in D1–N exactly when their first active day of the month is ≤ N, so one `GROUP BY` per user-month followed by plain `COUNTIF`s gives every window in a single pass. See [`comparable_windows.sql`](../examples/sql/comparable_windows.sql).

## Step 4. One cutoff date for the whole dashboard

Source tables land at different times. If each block used its own latest date, one tab would show the 17th and the next the 16th, and the two would not reconcile.

```text
cutoff = MIN(latest date of each source table)
```

Each table's own latest date is still recorded alongside the data, so a late table is visible instead of silently shortening the window.

## Step 5. Say exactly what is being counted

A user can belong to several buckets in the same month (several accounts, several programs). Two counting units are both legitimate and give different totals:

| Unit | Use when |
|---|---|
| Distinct users | The question is "how many people" |
| One bucket per user per month | Buckets must add up to the total, for example in a stacked chart |

For the second unit, each user is assigned to the bucket of their **first** qualifying transaction in the month, so buckets are disjoint and add up. The total is still computed separately with `GROUPING SETS`, never by summing.

The assignment uses `ARRAY_AGG(... ORDER BY ... LIMIT 1)` rather than `ROW_NUMBER()` over the whole table. `ROW_NUMBER()` sorts every row of the partition; `ARRAY_AGG … LIMIT 1` keeps one value per group as it goes. On the production table this cut one step from over half an hour to under five minutes. See [`first_touch.sql`](../examples/sql/first_touch.sql).

## Step 6. Size buckets from behavior, not membership

An account that invited five people but where only two transacted this month behaves like a two-person account. Size is counted from members who actually transacted in the month, so the bucket reflects use, not invitations.

## Step 7. Distinct users over any date range: HyperLogLog

Viewers also want "users between any two dates". Distinct counts per day cannot be added, and pre-computing every date pair is quadratic.

Each day stores a HyperLogLog **sketch** of its users instead of a count. Sketches merge: the union of any range is `MERGE` of that range's daily sketches, with an error well under 1% at the precision used. The dashboard labels these numbers as approximate.

See [`hll_any_range.sql`](../examples/sql/hll_any_range.sql).

## Step 8. Run in parallel, then check before shipping

About thirty independent queries run on a thread pool. Every output then goes through the [quality gate](06-quality-gates.md) before the build. A failure stops the deploy and the live site keeps yesterday's numbers.
