# 6. Quality gates

Nothing reaches a viewer without passing five layers of checks. Each layer targets a class of failure that produces wrong or stale numbers without raising an error.

| Layer | Checks | Failure it guards against |
|---|---|---|
| Infrastructure | Generators finished; every expected data file exists and parses; file sizes within a band of yesterday's | A partial or empty data file that the app would render as zeros |
| Data | Latest date per source table; data older than 3 days warns, older than 7 fails; no window ends after the cutoff | A source table that stopped updating while the dashboard kept presenting its last month as current |
| Definitions | Totals match anchor numbers from an independent query; children add up to parents for additive measures | A definition changed in one place but not in the official report |
| Code | A SQL linter with regression tests runs on every generator | See the rules below |
| Live | After deploy, the live site serves the new build and the numbers in it match the files | A deploy that reports success while viewers still get the previous build |

## The SQL linter

A small rule-based linter, with a test file of past mistakes that must keep failing:

| Rule | Mistake it caught |
|---|---|
| Partition filter must be a constant, not a subquery | A subquery in the partition filter made the warehouse scan every partition |
| The set of transaction types counted as "active" must be complete | One type was missing from a copy of the list |
| "First time" must come from the lifecycle table, not be recomputed | A local re-computation of "new user" inflated new users two to three times |
| No `ROW_NUMBER()` over a full large table | Minutes-long sorts; use `ARRAY_AGG … LIMIT 1` |
| Placeholder IDs removed before joins | One fake user absorbing thousands of rows |
| Large tables read once per query | Double scan cost |

## When a check fails

The build stops. The live site keeps the previous build, which means viewers see yesterday's numbers instead of wrong ones. The failure report names the layer, the file and the check.
