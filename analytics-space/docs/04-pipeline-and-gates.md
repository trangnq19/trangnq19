# 4. Pipeline and gates

## Waves

Each table has its own generator. Some generators read a file another one wrote, so the daily refresh runs in waves:

![Daily pipeline: wave 1 builds independent cubes in parallel, wave 2 reads files from wave 1, wave 3 follows; every generator runs its gates before writing; if all cubes are written the app is typechecked, built and deployed, otherwise yesterday's cubes stay live](../assets/daily-pipeline.svg)

The production script ran ten generators across the three products. When two generators were added later, a third wave was split out so that a daily cube that reads the monthly one never runs before it.

## Five gates, before writing

A generator that fails any gate writes nothing. Yesterday's cube stays live, so a viewer sees an older number, never a wrong one.

| Gate | Checks | Catches |
|---|---|---|
| Scan ceiling | Dry-run bytes under a fixed limit before the real query | A missing partition filter that would scan the whole history |
| Anchor totals | Grand totals equal numbers computed independently: a separate query in the re-creation, locked monthly figures in production | A forgotten `DISTINCT`, a filter that dropped rows, a definition drift |
| Additive children equal total | For sums, counts and (sum, count) parts, every split adds back to the total exactly | Rows filed under the wrong combination |
| Distinct children at least total | For distinct counts, every split covers at least the total | A group lost on the way, for example rows with a NULL dimension |
| Every combination and value present | All expected combinations exist; every value seen in the source is in the cube | A combination silently missing; a value that disappeared |

The re-creation runs the last four on every build. The [mutation check](../mutation_check.py) breaks the build three ways and confirms each is caught.

## Shipping cubes to the browser

All cubes together were about 5.5 MB raw. Imported statically, they swelled the space's code bundle to 4.4 MB (861 KB gzipped). They are now loaded on demand with dynamic imports when the space opens; the space itself is 138 KB (38 KB gzipped), and each cube is its own file. The screen renders immediately with "no number" placeholders and fills in as the cubes arrive.

## Coverage

| Product | Tables served from cubes | Monthly | Daily |
|---|---|---|---|
| Main product | 3 of 6 | yes | 1 of 3 |
| Receiving money | 1 of 1 | yes | yes |
| Collecting money | 4 of 4 | yes | yes |

Comparisons across the three products are only valid inside the window all of them cover, and the space shows the window each table actually has under the date picker.
