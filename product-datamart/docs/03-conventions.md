# 3. Conventions

## Naming

| Rule | Example |
|---|---|
| English, `snake_case`, at most three words | `first_active_date`, not `first_account_txn_active_date` |
| Do not repeat the table's entity | in `membership`: `is_hidden`, not `is_member_hidden` |
| No filler words | no `_flag`, `_value`, `_info`, `total_` on a sum |
| Suffix by type | `is_` / `has_` flags · `_count` · `_days` · `_amount`, `_balance` · `_rate`, `_pct` · `_date`, `_month`, `_datetime` · `_7d`, `_30d` windows |
| One word per concept across the model | owner, member, deposit, withdraw, txn, balance, source, visit |
| Columns named by another system keep that name | CRM and connected-sheet tables keep the names their readers expect |

**When not to add a column:** if it is one or two conditions on existing columns, write the conditions. Add a column only when the formula is long, used in many places, and easy to get wrong.

## Query rules

These are enforced by a linter (see [governance](06-governance.md)):

1. Filter partitions with constants, never with a subquery, or the warehouse scans every partition.
2. Read each large table once per query; filter at that read and reuse through CTEs.
3. Aggregate the many-rows side before joining.
4. Remove placeholder keys before any join.
5. Prefer `ARRAY_AGG(... ORDER BY ... LIMIT 1)` to `ROW_NUMBER()` over a whole large table.
6. Parameters (dates, thresholds, value lists) are declared once at the top of the file.

## Retention

The warehouse dataset has a default table expiry. A table created without an explicit expiry disappears after it.

- Tables the pipeline owns set an explicit "never expire" right after creation, in a separate statement, because setting it inside the `CREATE` does not override the dataset default.
- Scratch tables use a `TMP_` prefix and a 14-day expiry, so nothing temporary becomes permanent by accident.

## Cost

- Every scheduled query is dry-run first; its scanned bytes are logged.
- Each team's queries bill to its own project, so cost is visible per product.
