# 1. Layers and grain

## Four layers

| Layer | Owns | Allowed to | Not allowed to |
|---|---|---|---|
| raw | Source systems | Change without notice | Be read by anything but core |
| core | One row per real-world thing: account, membership, transaction, request | Resolve identity, remove duplicates, fix status meaning, drop placeholder IDs | Aggregate over time |
| derived | Behavior over time: user-month, lifecycle, sessions, traffic, attribution | Aggregate, label, window | Re-read raw; re-fix a trap core already fixed |
| serving | Wide tables for a named consumer | Join and rename | Add business logic |

## Seven clusters

The production model groups about 75 tables into seven clusters, each with one owner and one place in the daily pipeline:

| Cluster | Answers | Example grains |
|---|---|---|
| Core entity | What exists and what moved | account · account × person · transaction · request |
| User lifecycle | Who is active, new, retained, resurrected, churned | person × month |
| Events and sessions | What people saw and tapped before acting | event · event × parameter · session · person × day |
| Growth tactics | Who received which reward, notification or banner | person × tactic × day |
| Attribution | Which tactic gets credit for an active user | active person × month |
| Serving | Flat tables for dashboards, bots and connected sheets | one row per entity the consumer needs |
| Segments | Attributes in the format the CRM expects | person |

## The grain contract

Every table states, at the top of its SQL:

```sql
-- grain: one row per account x month with any counted user action
-- key:   (account_id, month)
```

and a test proves it:

```sql
SELECT account_id, month, COUNT(*) FROM account_month GROUP BY 1, 2 HAVING COUNT(*) > 1
```

A table whose key can legitimately repeat says why (for example, one row per person × tactic × day when a person can receive the same tactic twice), and readers count it with `COUNT(DISTINCT key)`.

## Why derived tables exist at all

Most dashboard questions could be answered from the transaction fact directly. Derived tables exist because three questions cannot be answered cheaply or consistently that way:

1. **"Is this person new this month?"** needs the person's whole history. Computing it inside every query is slow and every copy drifts. One lifecycle table answers it once.
2. **"How big was this account in March?"** cannot use the membership snapshot, which only knows today. Account size is derived from who transacted in the month.
3. **"How many active users?"** depends on which transaction types and statuses count. One user-month table fixes that definition in one place.
