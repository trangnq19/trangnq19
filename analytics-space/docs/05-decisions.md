# 5. Decisions and trade-offs

## Pre-computed cubes, not live SQL

| Option | Gains | Costs | Chosen? |
|---|---|---|---|
| Live SQL per click | Any combination, always current | Warehouse access and cost per click; every query must avoid the known traps without review | No |
| Pre-computed cubes, shipped as files | Instant, cheap, reviewed once, works without warehouse access | Depth capped; refreshed daily | **Yes** |
| A semantic-layer server with rollups | Rollups and an SQL API | Another service to run and secure; viewers still need network access to it | Not needed for this scale |

The cube design is the same idea as a semantic-layer tool's pre-aggregations. Shipping them as static files removed the server entirely: viewers never touch the warehouse, and a filter click is a lookup.

## No AI-computed numbers

When the pivot was first built, one proposal was to let an AI agent compute each answer live from whatever fields the user dragged, "to make sure it is accurate". It was rejected:

1. The errors this tool exists to prevent are discipline errors, not reasoning errors. A distinct count cannot be added across groups. A cube applies that rule once, the same way every time. An agent writing fresh SQL has to remember it on every request.
2. Both earlier incidents in the team, a KPI sheet that added overlapping groups and a "new user" count computed locally that came out two to three times too high, were cases of computing instead of reading a settled number. A live agent repeats exactly that mechanism.
3. Live queries skip the review every production query goes through.

What AI may do: explain a number that is already in a cube, and suggest which field to remove to get an exact number. The condition to revisit this: the combinations people need outgrow what can be pre-computed, and generated SQL can be locked to templates that pass the same gates before anything is shown.

## k = 3

| k | Combinations for 8 dimensions | Covers |
|---|---|---|
| 2 | 37 | Row × header, or row + filter |
| **3** | **93** | Row × header + one filter, or two rows × header |
| 8 (full) | 256 | Everything, at nearly three times the build and file size |

Three matches how people pivot. The cost is stated in the product instead of hidden: a fourth dimension shows "no number" and the reason.

## Delete the estimates first

The estimate branch was removed from the app before the cubes existed. For a while many cells went from a number to "no number". That was the honest state: the old numbers had no basis. Coverage came back as each cube passed its gates.

## Still open

- Incremental builds, so the daily refresh stops rescanning history.
- Three of the main product's tables are not cubed yet; the event table is the most expensive.
- The user-activity definition in the cubes predates the current one and needs a rebuild to match.
