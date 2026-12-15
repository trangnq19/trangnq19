# Analytics Space: a drag-and-drop pivot where every number is exact or explicitly missing

Analytics Space is the self-serve part of the internal data portal I built for Social Payment products at a fintech company. A business user picks up to two tables from a data catalog, drags fields into rows, header, value and filter, and gets a pivot table. Under it sits a semantic layer and a set of pre-aggregated cubes, the same idea as the rollups of a semantic-layer tool, built in-house and shipped as static files.

The one rule the whole design serves: **any combination a user can drag returns either the exact number or a clear "no number", never an estimate and never a sum of distinct counts.**

The [`engine/`](engine/) folder is a small, runnable re-creation on synthetic data, with the same catalog, the same cube format, the same gates and the same lookup rules. No production code, schema or data is included.

## 1 · Why it was needed

Product and growth teams wanted to slice numbers themselves instead of filing a data request for every cut. A pivot tool existed, but under the surface:

- **Most cells were estimates.** On the main product only about 9 of 13 fields were real numbers. The rest were the monthly total multiplied by a fixed share, for example "wallet = 62% of users". On the two other products no field was real. The numbers looked precise and were made up.
- **The tool mapped pairs by hand.** Each "one dimension × one measure" pair was wired individually. With 5 measures, 5 row fields, 5 header fields and 5 filters, the combinations cannot be wired by hand, and every filter broke them.
- **People were counted as if they could be added up.** Active users are a distinct count. A user active in June and July is one person, not two. Adding rows overstates the total, the same mistake that had already inflated a KPI sheet and a "new user" figure two to three times.

## 2 · What it optimizes

| Goal | Before | After |
|---|---|---|
| Correctness of every cell | About a third of the main product's fields, and all of the other two, were estimates | Every cell is read from a cube that passed five gates, or says "no number" and why |
| Coverage of combinations | Only the pairs someone had wired | Every combination of up to 3 dimensions, per table; smaller tables get the full cube |
| Response time | Depended on what was wired | A dictionary lookup in the browser; nothing is queried at click time |
| Warehouse cost | — | One scan per cube per day for every combination, with a scan ceiling checked by dry-run |
| Totals of people | Rows added up | Totals read from the coarser combination; a toggle shows the sum of rows next to it when they differ |

## 3 · The solution

![Architecture: datamart tables and a semantic catalog feed a daily cube generator with five gates; cube files are loaded by the app, where a lookup engine answers every pivot with an exact number or no number](assets/architecture.svg)

Four parts, each in its own document:

1. **A semantic catalog** ([doc](docs/01-semantic-layer.md)). Each table exposes a few business fields on top of its raw columns. Every field says which zones it may go to. Every value is a pair (field, aggregation), and additivity belongs to the pair: `COUNT(txn_id)` adds up, `COUNT(DISTINCT txn_id)` does not.
2. **Cubes built in one scan** ([doc](docs/02-cube-build.md)). For each table the generator lists every combination of up to k = 3 dimensions and computes them all in one `GROUP BY GROUPING SETS` query. An 8-dimension table needs 93 combinations instead of 256.
3. **A lookup engine, not a calculator** ([doc](docs/03-lookup-engine.md)). The browser reads the combination that equals rows ∪ header ∪ filters. Additive values may be added up from a finer combination; distinct counts never are.
4. **A daily pipeline with gates** ([doc](docs/04-pipeline-and-gates.md)). Generators run in waves, each one checks its cube against independent numbers before writing, and a failure keeps yesterday's cubes live.

![Combinations to pre-compute: full cube grows as 2 to the n; capping the depth at 3 keeps 8 dimensions at 93](assets/k-cap.svg)

What the user sees, re-drawn with synthetic numbers:

![Analytics space screen with a field panel, drop zones, an exact pivot with totals read from the cube, and a four-dimension pivot that shows no number and the reason](assets/workspace.svg)

## 4 · Results

- **No estimates left.** The estimate branch was deleted from the app. A cell is "✓ Exact" or "— No number".
- **Three products in one space.** 8 of the 11 catalog tables across the three products are served from cubes, 6 of them also by day.
- **A bug found by the design itself.** Once totals had to come from the cube, the old "Total" row was shown to be adding distinct counts: 3.1× to 11.5× too high depending on the table. The fix reads totals from the coarser combination, and a toggle shows the sum of rows only where the two differ.
- **Fast to open.** Cube files load on demand when the space opens. The space's own code went from 4.4 MB to 138 KB (861 KB to 38 KB gzipped).
- **A clear line for AI.** An assistant may explain a number from the cube. Computing numbers live from whatever fields a user dragged was considered and rejected; the reasons are in [decisions](docs/05-decisions.md).

Limits, stated in the product: combinations of 4 or more dimensions show no number; the cubes are rebuilt in full each day, about 112 GB scanned, not yet incremental; daily cubes cover a shorter window than monthly ones.

## Run it

```bash
pip install duckdb pyyaml
python analytics-space/run.py
```

It writes synthetic source tables, builds one cube per catalog table with its five gates, tests the eight lookup rules, and answers the pivots shown above:

```text
  transaction: 6 dimensions, k=3 -> 42 combinations, 786 rows, one scan
    pass  anchor_totals_match_direct_query
    pass  every_combination_present
    pass  additive_children_equal_total
    pass  distinct_children_at_least_total
    pass  every_dimension_value_present

  Rows: Month × User type · Header: Rail · Filter: Status is success · Value: Active users
  No number: 4 dimensions, cube pre-computes up to 3

  what adding up rows would show as the total
  dimension   value              sum of rows    real total  overstated
  month       active_users             8,152         4,000       2.04×
  role        active_users             4,000         4,000       1.00×
```

The last table is why overlap cannot be labelled once per dimension: the same value is overstated 2× by month and not at all by role.

```bash
python analytics-space/mutation_check.py
```

| Mutation | Caught by |
|---|---|
| Forget `DISTINCT` in the cube query | `anchor_totals_match_direct_query` |
| Drop rows whose dimension is NULL | `anchor_totals_match_direct_query`, `every_dimension_value_present` |
| Mark a distinct count as additive | lookup rule tests |

## Read more

| # | Document | Covers |
|---|---|---|
| 1 | [Semantic layer](docs/01-semantic-layer.md) | Catalog, zones, (field, aggregation) pairs, what a field card tells the user |
| 2 | [Cube build](docs/02-cube-build.md) | k per table, `GROUPING SETS`, real NULL vs rolled-up NULL, the file format, averages as (sum, count) |
| 3 | [Lookup engine](docs/03-lookup-engine.md) | The rules, totals, the distinct-vs-sum toggle, "no number" with a reason |
| 4 | [Pipeline and gates](docs/04-pipeline-and-gates.md) | Waves, the five gates, cost, loading cubes on demand |
| 5 | [Decisions](docs/05-decisions.md) | Why not live SQL, why not AI-computed numbers, why k = 3, what it costs |

The same cube idea appears briefly in the [Insight Hub](../insight-hub/) case study, which covers the portal as a whole.
