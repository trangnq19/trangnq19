# Case study: two problems, their root causes and the tech behind the fix

Two things kept slowing growth decisions down: metrics that did not agree with each other, and numbers and user research that never met. This page tells how each one was traced to its cause and what was built to fix it.

![Sequence: every morning the datamart is tested and cubes are pre-computed and checked; research findings are stored after each interview; when someone asks in the app or through an AI assistant, Insight Hub returns the number and the findings that explain it, and the warehouse MCP gives detail on the same tables](../assets/question-to-answer.svg)

The diagram reads top to bottom, and a dot walks through the steps in order. The two red cards are the problems; the yellow frame and the orange box are where each is dealt with. The first two frames happen ahead of time, which is why the third one is instant.

## 1 · Metrics synchronization

The first sign was small. Active users came out about 1% higher in one report than in another. Then a "new user" figure in an ad-hoc query turned out two to three times the official one. Then it became clear that roughly a third of the fields in the self-serve tool were not measured at all; they were the total multiplied by a fixed ratio.

None of these was a bug in the usual sense. Each number was computed correctly by its own logic. The trouble was that there were many logics. The raw ledger has quirks: the person's ID sits in a different column for one transaction type, a split transfer is stored as a parent row plus its children, a status column changed meaning at some point. Every report and every query handled those quirks in its own way, from memory. Nobody owned the definition, nothing was written down, and nothing stopped one copy from drifting away from the others.

So the fix was not another reconciliation. It was to make the metric a shared asset that can only be written once. Each metric is declared in a small YAML file, [`metrics.yaml`](../product-datamart/semantic/metrics.yaml): what it counts, which filters apply, whether it can be added up, which dimensions may cut it. A short compiler, [`semantic.py`](../product-datamart/semantic/semantic.py), turns that declaration into SQL. Nobody writes metric SQL by hand any more, so there is no second copy to drift.

The compiler also says no. It refuses a dimension the metric's table does not have, and it refuses to add up a metric that is not additive, which is exactly the mistake behind the 1%. Any SQL that goes through the layer has to be a SELECT, on a registered table, with a partition filter. And before a definition change ships, a set of [golden checks](../product-datamart/semantic/run_golden.py) has to stay green.

Underneath sits the [datamart](../product-datamart/model/), where each of those ledger quirks is fixed once, in the lowest layer that can fix it, with tests; a [mutation check](../product-datamart/mutation_check.py) breaks the model on purpose to prove the tests can fail. On top, the self-serve tool reads a [pre-computed cube](../insight-hub/examples/cube/build_cube.py) and only looks numbers up. It never sums distinct counts, and where a combination was not computed it shows "no number" instead of an estimate.

Two smaller decisions did a lot of work. Everything on the dashboard shares one cutoff date, the latest day every source has reached, so two tabs cannot disagree because one table landed late. And every month is cut at the same day count, so a half month is never compared with a full one.

Today the production registry holds 77 metrics. The monitor view, the cube, CRM growth segmentation, the forecast and the warehouse MCP all read the same definitions, and when a morning check fails, viewers see yesterday's number instead of a wrong one.

## 2 · Bringing numbers and research together

A metric could drop while the interview that explained it sat unread in a slide. That was the second problem, and it was less about tooling than about shape. Numbers lived in dashboards and sheets. Research lived in slides, notes and recordings. The two had no common vocabulary, so nothing said which segment a finding was about, and nobody was sure which source to ask for which kind of question.

The first move was to store both kinds of evidence as the same thing. A finding that comes out of an analysis and a finding that comes out of a survey or an interview are one record with the same fields: the statement, the evidence behind it, where it came from, how confident it is, who reviewed it, and what it means for the product ([`schema.sql`](../insight-hub/examples/insights/schema.sql)). Evidence is required on every row. Once they look the same, a survey result and a number can be read side by side and argued with in the same way.

The second move is what actually joins them: research is cut by the same segments the datamart uses. When a survey reports its answers for the same groups a dashboard reports its numbers for, "why" and "how many" land in the same place. Each finding carries that segment name, and the search uses it before it falls back to matching words ([`search.py`](../insight-hub/examples/insights/search.py)).

Then there is the question of where to ask. People were asking a dashboard why, and asking interviews how many. So the assistant follows a few written rules: a figure goes to the metric layer, a trend goes to several periods of it, a "why" goes to research first, and "what do we already know" goes to the reviewed insights. A question that mixes them calls more than one ([`router.py`](../insight-hub/examples/insights/router.py)).

Not all evidence is equal, and the system says so. Interviews are the source; an insight is the distilled version. An answer to "why" comes back with the participant's own words, not a summary of them. Interview findings need a manager's approval before they become insights, and a finding saved from a conversation is stored only when someone asks for it, tagged with where it came from.

A few habits hold the whole thing together. No number goes out without its date and no finding without its source. When the store has nothing, the answer is "nothing here yet, send a data request", never a guess, and weak matches are flagged as weak. The assistant can use two MCP servers and each has its lane: the company's data warehouse MCP for live and company-wide numbers, Insight Hub for the why, the reviewed insights and how a feature works. Money figures are hidden from the assistant by default; only an allowlist of counts and rates gets through.

The result is that a business user asks once, in the app or through an assistant, and gets the number and the reason together, each with its source. The store holds 140 reviewed insights today, every one with its evidence.

It is not finished. Tags are still free text, so the same idea shows up under two spellings. Evidence is kept as text and does not update when the metric does. And research meets numbers at segment level, not person by person. Those are the next things to fix.

To see it work, run `python insight-hub/examples/insights/answer.py`. It routes four questions and prints the number and the findings for each.

## Terms

| Term | Meaning |
|---|---|
| **Product datamart** | Tested tables rebuilt every day from the payment ledger, user profiles and app events. One table per business question: who is active, who is new or churned, how big an account is. |
| **Insight** | A research finding from an interview or survey, uploaded by the research team and stored with the participant's quote, its source, a confidence level and a reviewer. |

## See it run

All code here is rewritten from scratch on synthetic data. No company code, schema or numbers are included.

| Command | What you see |
|---|---|
| `python product-datamart/run.py` | The model built layer by layer, 12 tests, then the naive query next to the modeled table |
| `python product-datamart/mutation_check.py` | The model broken on purpose five ways, each caught by a named test |
| `python insight-hub/examples/cube/build_cube.py` | A K=3 cube built in one scan, with self-checks, and how much summing would have double counted |
| `python product-datamart/semantic/run_golden.py` | Metrics compiled from YAML, checked against the serving table, with guardrails rejecting unsafe SQL |
| `python insight-hub/examples/insights/answer.py` | One question answered with the number and the matching research findings |

Run from the repository root. Needs Python 3.10+ and `pip install -r requirements.txt` (DuckDB and PyYAML).

## Deep dives

| Folder | Covers |
|---|---|
| [Product datamart](../product-datamart/) | Layers and grain, data traps, conventions, pipeline, schema changes, governance, the runnable model and semantic layer |
| [Insight Hub](../insight-hub/) | Architecture, semantic cube, dashboard generator, user insight hub, quality gates, decisions and trade-offs |
