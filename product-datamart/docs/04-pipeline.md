# 4. Pipeline

One daily DAG builds the whole model. Tasks are grouped by cluster, and groups run in dependency order:

```mermaid
flowchart LR
    W[0 · wait for sources] --> C[1 · core entity]
    C --> A[2 · user attributes]
    C --> E[3 · events and traffic]
    C --> G[4 · growth tactics + attribution]
    E --> G
    C & E & G --> F[5 · serving tables]
    A --> S[6 · segments]
    F --> R[7 · reports]
```

## Waiting for late sources

One upstream source (notification logs) lands at an unpredictable time. A fixed start time either runs on half the data or waits too long. The sensor before that branch passes on whichever comes first:

1. the source has reached the usual share of a full day's volume,
2. the row count stopped growing between two checks and has reached a lower share,
3. a hard deadline.

The thresholds came from looking at how much of a day typically arrives by each hour. On quiet days the final share is lower, so the threshold is not raised to the typical full-day level.

Branches that do not need that source do not wait for it: reports run as soon as the tables they read are ready.

## Incremental loads

| Pattern | When | How |
|---|---|---|
| Cumulative fact | Source is append-only by day | Delete yesterday's partition, insert yesterday |
| Snapshot fact | Source is a daily snapshot that can revise old rows | Delete yesterday's partition, insert; full rebuild deduplicates by latest snapshot |
| Merged fact | Built from other facts | Delete and insert yesterday from the upstream facts' same partition |
| Event fact | App events mapped to product actions | Map with a maintained event dictionary; validate new event names against 7 days of real data before mapping |

## Backfill

A newly created incremental table holds one day. Backfill is a separate, explicit run over a date range. The table's contract states whether backfilling changes numbers already reported, and how far back the source allows (a source that keeps 45 days cannot be backfilled further).

## Deploying changes

- SQL paths in the DAG are relative to one search path and must match the deployed repository exactly. A file moved in the repository but not in the scheduler fails at template load, so a move ships as a table of old path → new path plus the list of files to delete.
- A deploy package contains the changed SQL, the DAG file, and that list. Nothing else.
