# 2. Identity and traps

Each trap below follows the same pattern: the symptom it produces, where it is fixed, and the test that keeps it fixed. All six are reproduced in the synthetic [`raw/make_raw.py`](../model/raw/make_raw.py).

## 1. The person's ID depends on the transaction type

**Symptom:** split by transaction type, one type shows volume but no users.

**Fixed in core:** one `person_id` column, resolved per type, so nothing downstream ever chooses a column.

```sql
CASE WHEN txn_type = 'deposit_bank' THEN bank_payer_id ELSE user_id END AS person_id
```

In production the rule is a small mapping per transaction type, kept in one place. Some system-generated rows carry no person at all; they are attributed to the account owner only where the business definition says so.

**Test:** no bank deposit without a person (`bank_deposits_have_person.sql`).

## 2. Parent and child rows for one movement

**Symptom:** volume for one transaction type is about double the finance figure.

**Fixed in core:** parent rows are removed; children are kept because they carry the real destinations.

**Tests:** before trusting the removal, check that children always add up to their parent (`split_parent_equals_children.sql`); if a parent ever has missing children, removing it would lose money. Then reconcile money and row counts between the fact and the raw ledger counted once (`amount_reconciles_to_raw.sql`).

## 3. A status column that changed meaning

**Symptom:** older months show no active users when filtered on "completed". Before a system change, finished transactions stayed in an intermediate status.

**Fixed in core:** the rule depends on the period, and on the purpose:

| Purpose | Before the change | After the change |
|---|---|---|
| Counting people | anything not failed | completed or later refunded |
| Counting money | anything not failed | completed only |

A refunded transaction still shows that the person acted, so it counts for activity; the money came back, so it does not count for volume.

**Test:** active users in the serving table must equal an independent count taken straight from the fact (`kpi_matches_direct_count.sql`). Filtering status "the way it works today" anywhere downstream breaks this.

## 4. Placeholder IDs

**Fixed in core:** `NULLIF(person_id, '0')` (plus empty strings where the source uses them), before any join or `GROUP BY`. A placeholder that survives to a join matches every other placeholder and creates one enormous fake user.

**Test:** `no_placeholder_person.sql`.

## 5. Snapshot tables used for history

**Symptom:** the account size distribution never changes when you move back in time.

**Fixed in derived:** size is the number of people who transacted in the account that month (`account_month.sql`). The snapshot is still used, but only for "now" questions.

**Test:** people transacting in an account can never exceed its members (`account_size_not_above_membership.sql`).

## 6. Distinct counts added up

**Fixed in serving and in every consumer:** totals are computed directly, never summed from groups. The cube tool that reads this model enforces it with a per-measure "additive" flag.

**Test:** lifecycle labels must add up to active users, and last month's active users must split exactly into this month's retained and churned (`lifecycle_adds_up.sql`, `churn_matches_previous_month.sql`). These pass only because each person has exactly one label per month.

## A general rule that came out of these

Three kinds of change break a model without an error, and every schema review checks for them:

1. A column that keeps its name but changes its meaning.
2. An ID that moves to another column for one slice of the data.
3. A table that starts holding several rows per key.
