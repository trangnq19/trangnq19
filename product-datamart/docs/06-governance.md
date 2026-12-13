# 6. Governance

## The definition contract

A new table or metric is not handed to engineering until its spec answers eight questions:

1. The business question it answers, and the ones it does not.
2. Grain, and the expected rows per key.
3. Identity key, and the rule when the key is empty for a slice.
4. Upstream sources, fully qualified.
5. Default filters (status, transaction types, scope), stated explicitly, with no implicit default.
6. Partition and retention, including how far back the source allows.
7. Backfill range, and whether backfill changes reported history.
8. Acceptance assertions.

## Assertions

Every table ships with at least two:

| Kind | Example |
|---|---|
| External | The table's total matches an independent, locked source for the same period, within a stated tolerance |
| Internal | Grain holds (`COUNT(*) = COUNT(DISTINCT key)`), or no orphan rows after a join |

They rerun after every deploy and at every month close. A failing assertion is investigated in a fixed order before the data is called wrong: did a column change meaning, is it seasonality or a campaign, is the check itself wrong.

## Schema documentation generated from code

The schema reference is generated from the SQL that builds each table, not written by hand, so it cannot drift from what runs. A command-line lookup answers "which tables have this column", "what is this table's grain", and "does this event exist" in under a second.

## Lint before deploy

A linter runs on every SQL file before it ships and blocks on errors:

| Blocks | Warns |
|---|---|
| Syntax errors · unknown columns · reading a column under access policy (it fails the whole query) · reading a deprecated table · a `CREATE` without expiry · a large table without a partition filter | A large table read twice · a join without an equality · `CAST` on a join key · `ROW_NUMBER()` over a large table · many `COUNT(DISTINCT)` in one query |

The linter has its own regression tests: a folder of SQL files that reproduce past mistakes, each of which must keep failing.

## Output tables stay close to the data

Analysis queries return counts, sums and one-step ratios (with numerator and denominator beside them), cut by period and group. Scores, lifts, rankings and good/bad labels are left to the write-up. Readers see the pattern before they see a conclusion, and the table stays neutral.
