# Trent · Product Growth & Analytics Lead

Product growth and analytics lead in fintech, responsible for Social Payment products. Works with Product, Growth, Marketing and Data Engineering to give the business one reliable view of user growth, from acquisition and activation through retention. Currently building the data foundation behind that view: a product datamart with one tested definition per metric, a self-serve Insight Hub that joins numbers with user research, and the daily reporting, segmentation and forecasting the business team runs on. Previously led CRM and loyalty in ride-hailing and on-demand logistics, with earlier work in business development strategy and consumer insight. Keen on no-code analytics and applied AI.

## Products

| Product | What it is | Problem it solves |
|---|---|---|
| **Product datamart** | One tested definition per metric, rebuilt daily | Metrics did not agree across reports |
| **Insight Hub** | Numbers and user research in one place, in an app or through an AI assistant | Numbers and research lived apart |
| **Business outputs** | Monitor view, CRM growth segmentation and MAU forecast, all read from the datamart | Manual reporting; each output had its own numbers |
| **Customer data platform** | One profile per user, pushed daily from a CDP datamart to an engagement platform, with 15 lifecycle journeys built on it (previous role, on-demand logistics) | Every audience was a one-off SQL query and a static list of user IDs |

How the first three work, the root causes behind each problem and the tech used: **[case study](case-study/)**. How the customer data platform was designed: **[customer data platform](customer-data-platform/)**.

## Impact

- **One number per question.** 77 metrics, each with a single tested definition. Estimated self-serve fields went from about a third to none.
- **Faster and hands-off.** The heaviest daily step went from over 30 minutes to under 5. Reporting refreshes with zero manual steps, and a failed check never reaches viewers.
- **Research that can be reused.** 140 reviewed insights in one searchable store, each with its source.
- **Audiences without hand-built lists.** 27 shared attributes in one registry and 15 lifecycle journeys replaced one SQL query and one static tag per campaign; the daily sync sends only changed profiles.
- **Analysis that changed decisions.** Six cases where the first reading was wrong and the second cut changed what was done, for example a reminder audience cut to the quarter that can respond: **[analysis case studies](analysis/)**.

## Stack

`BigQuery SQL` · `Airflow` · `Python` · `TypeScript / React` · `Express` · `Postgres` · `Vercel` · `MCP` · `Insider`
