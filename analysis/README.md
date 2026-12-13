# Analysis case studies: six findings the first cut got wrong

Each of these started with a reading that looked right and was wrong, or right for a different reason. They are written as: what the first look said, what the second cut showed, how it was found, and what was decided.

The product is a shared-money account with an owner and optional members. Figures are rounded or given as ratios; absolute numbers and internal names are left out.

| # | First reading | What was actually true |
|---|---|---|
| 1 | More activity means better retention | True for owners, false for members: an average of two opposite relationships |
| 2 | The largest low-retention group is the biggest opportunity | Most of it had never started; the reachable part was about a quarter |
| 3 | Users with more accounts retain better, so push a second account | The second account is a marker of engagement, not a cause |
| 4 | Retention improved this year | It was flat; the mix of where users came from had changed |
| 5 | A channel is bringing in many new users | About seven in ten of them were not new |
| 6 | Users who skip a month are at risk and need a reminder | More than half come back on their own; only one segment responds |

## 1. An average that hid two opposite relationships

![Line chart: owner retention rises with account size, member-only retention falls](charts/finding-1.svg)

**First reading.** Across all segments, next-month retention rises with conversion, and the fit is strong. The CRM plan concluded: push everyone to be more active.

**Second cut.** Refitting by role gave three different lines. For owners, activity and retention move together. For members the slope is flat and the fit is close to zero. A further cut by account size showed members going the opposite way to everyone else: owner retention rises as the account gets bigger, member retention falls.

**How it was found.** Refit the same regression per role instead of trusting the pooled one; then cross role with account size. The mechanism came from splitting "active" into depositing and spending: members deposit into someone else's account but almost never spend from it, so their activity builds no habit. In large accounts a few people carry it and the rest drift away.

**Decision.** Activity nudges only for owners. For members the goal changed from "be more active" to "own or co-own an account", measured by role upgrades instead of conversion.

**Still unproven.** Ownership may reflect motivation that was already there. The action was specified with a 10 to 20% holdout.

## 2. Headroom that was mostly not reachable

![Segmented bar: 60% never deposited, 25% deposited then stopped, 15% active](charts/finding-2.svg)

**First reading.** Solo owners have the lowest retention and the most headroom, about 15 points below their own ceiling. They looked like the place to spend.

**Second cut.** About three in five solo owners had never made a first deposit. Only about a quarter had deposited and then stopped. The rest were already active.

**How it was found.** Set each cell's ceiling from the retention of its own stable core, so headroom came from data, not extrapolation. Then split the group by what users had actually done, not by its current status.

**Decision.** Reminders aimed only at "deposited, then stopped", about a quarter of the audience the plan started with. Users who never started were treated as a product problem (a goal, a second person, a reason to keep money there), not a messaging one.

## 3. A marker that looked like a lever

![Bars: one account 50%, two or more 70%, second account without a new deposit 6%](charts/finding-3.svg)

**First reading.** Owners with two or more accounts retain far better than owners with one, roughly 70% against 50%. The obvious move is to push everyone to open a second account.

**Second cut.** Owners who opened a second account but did not deposit again retained at about a tenth of that rate. The number of accounts was standing in for engagement that already existed.

**How it was found.** Split second-account openers by whether they deposited again afterwards, instead of comparing "one account" with "two or more".

**Decision.** Do not target the count. Before treating a second account as a lever, test it: compare openers who re-deposit with openers who do not, against a holdout.

## 4. An improvement that was a change of mix

![Two panels: by year 54% and 53%; by entry source 64% and 50%](charts/finding-4.svg)

**First reading.** Retention of this year's cohort looked better than before.

**Second cut.** Like for like, it was level with an ordinary month of the previous year, within a point. What had changed was where users came from: those who arrived from an existing shared account retained more than ten points above those who opened directly.

**How it was found.** Hold the cohort type fixed and compare the same kind of month across years; then split by entry source. The year effect disappeared and the source effect remained.

**Decision.** Stop reporting the year-on-year figure as progress. Track retention by entry source, and treat the high-retention entry path as the thing to grow.

## 5. New users who were not new

![Segmented bar: 30% new to the service, 34% switched channel, 36% returning](charts/finding-5.svg)

**First reading.** One fast-growing channel reported a large number of new users each month.

**Second cut.** Only about three in ten were new to the service. About a third were existing active users who had switched channel, and about a third were returning users. Growth in that channel was largely movement between channels.

**How it was found.** Join each "new" user of the channel to their history across the whole service, instead of within the channel only. Net growth was then rebuilt as new, plus returning, minus lost.

**Decision.** Report channel growth net of switching. Count acquisition only for users new to the service.

## 6. Churn that was not churn

![Bars: returns on their own 54%, depends on a rhythm 40%, goal reached 5%, never understood 1%](charts/finding-6.svg)

**First reading.** Retained users who skip a month are at risk, so reminder cost was spread over the whole retained base.

**Second cut.** More than half of the retained base returns on its own after a quiet month. About one in twenty leaves because the account's goal was reached, which is the designed outcome. Only one segment, about two in five, depends on a regular rhythm and breaks when it is interrupted; it is also the only one with a measured lift from reminders.

**How it was found.** Label each retained user by the pattern of their main account, size each label, and check where a measured lift existed. The retained base was first reconciled to the official figure; a self-computed version came out 11% low and was dropped.

**Decision.** Reminder budget concentrated on the rhythm-dependent segment; about three in five retained users left alone.

**Still unproven.** "Returns on their own" had not been A/B tested.

## How these were checked

- **Predictor or lever.** A model of which new owners stay reached a holdout AUC of 0.76 on three first-month behaviors. Removing the one predictor that could explain itself kept the result, and a second cohort from a non-holiday period gave the same ranking. It was still reported as a predictor, with an experiment specified to test it.
- **Reconciled before use.** Base figures were matched to the official numbers first. Where a self-computed figure disagreed, the official definition won and the gap was explained.
- **What would prove it wrong.** Each analysis shipped with the conditions under which its conclusion fails.
