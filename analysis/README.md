# Six findings the first cut got wrong

Each case started with a reading that looked right. Each one is also a common analytics mistake, named at the end of its section.

The product is a shared-money account with an owner and optional members. Figures are rounded; absolute numbers and internal names are left out.

| # | Finding | The mistake behind the first reading |
|---|---|---|
| 1 | Activity helps retention for owners, not for members | Trusting a pooled average |
| 2 | The biggest opportunity was mostly unreachable | Sizing by headroom instead of by who can respond |
| 3 | A second account marks engagement, it does not create it | Reading a correlation as a lever |
| 4 | Retention did not improve; the mix changed | Comparing periods without holding the mix fixed |
| 5 | Seven in ten "new" users were not new | A definition scoped too narrowly |
| 6 | Most users who skip a month come back on their own | Treating every lapse as risk |

---

## 1. The average that hid two worlds

![Line chart: owner retention rises with account size, member-only retention falls](charts/finding-1.svg)

The CRM plan rested on one chart: across all segments, the more users transact in a month, the more of them come back the next. The fit was strong. The conclusion wrote itself: push everyone to be more active.

The same regression, run once per role, gave three different lines. For owners the relationship held. For members it vanished: flat slope, fit close to zero. Cutting further by account size made it stranger. Every other group retained better as the account grew. Members retained worse.

Splitting "active" into its two parts explained it. Members deposit into someone else's account and almost never spend from it. Their activity is a transfer, not a habit. In a large account a few people carry it and the rest drift off.

So the nudges stayed for owners only. For members the goal became owning or co-owning an account, measured by role upgrades. Because ownership might only reflect motivation that was already there, the action was specified with a 10 to 20% holdout.

> **The mistake: trusting a pooled average.** A strong overall fit says nothing about whether the relationship holds inside each group. Refit per segment before acting on it.

---

## 2. Where is the headroom, and can anyone reach it?

![Segmented bar: 60% never deposited, 25% deposited then stopped, 15% active](charts/finding-2.svg)

**Which group has the most room to improve?**
Solo owners. Their retention sat about 15 points under the retention of their own stable core, the largest gap of any group.

**So that is where the budget should go?**
That was the plan. The gap is real, but it describes the group, not the people a message can move.

**Who is actually in the group?**
About three in five had never made a first deposit. About a quarter had deposited and then stopped. The rest were already active for several months.

**Which of them can a reminder reach?**
Only the middle one. Someone who never started has nothing to be reminded of, and someone already active does not need it.

**What changed?**
The reminder audience shrank to about a quarter of the number the plan started with. The never-started group was handed to product as a different problem: give a solo account a goal, a second person, or a reason to keep money in it.

> **The mistake: sizing by headroom.** A gap to the ceiling is not an audience. Split the group by what people have done, and count only those an action can reach.

---

## 3. Claim, test, verdict

![Bars: one account 50%, two or more 70%, second account without a new deposit 6%](charts/finding-3.svg)

| | |
|---|---|
| **Claim** | Owners with two or more accounts retain far better than owners with one, about 70% against 50%. Getting people to open a second account will lift retention. |
| **What would make it false** | If opening a second account without any other change in behavior does not come with better retention. |
| **Test** | Take everyone who opened a second account and split them by whether they deposited again afterwards. |
| **Result** | Those who opened a second account and did not deposit again retained at about a tenth of the two-account rate. |
| **Verdict** | The count of accounts stands in for engagement that already existed. It is a marker. |
| **Decision** | Do not set a target on the number of accounts. Treat "second account" as a lever only after an experiment with a holdout says so. |

> **The mistake: reading a correlation as a lever.** People who do X retaining better does not mean making people do X will help. Ask what else is true of them, and find the subgroup that did X without it.

---

## 4. The same data, read twice

![Two panels: by year 54% and 53%; by entry source 64% and 50%](charts/finding-4.svg)

| What the report said | What a like-for-like comparison showed |
|---|---|
| Retention of this year's cohort is up | Compared with the same kind of month last year, it is level, within a point |
| The product is retaining better | The product retains the same; a larger share of users now arrive by a path that always retained better |
| Keep doing what we are doing | Find out why that path retains better, and grow it on purpose |

How the second reading was reached:

1. Fix the cohort type and compare the same kind of month across the two years. The year effect disappeared.
2. Split each cohort by where the user came from. Users arriving from an existing shared account retained more than ten points above users who opened directly.

The year-on-year figure was dropped as a measure of progress, and retention is tracked by entry source instead.

> **The mistake: comparing periods without holding the mix fixed.** A rate can move because behavior changed or because the population did. Check the composition before crediting the product.

---

## 5. What "new" was counting

![Segmented bar: 30% new to the service, 34% switched channel, 36% returning](charts/finding-5.svg)

One channel reported a large and growing number of new users every month. The number was correct by its own definition: new to that channel.

```text
"new" in the channel  =  new to the service        about 3 in 10
                      +  already active elsewhere,  about a third
                         switched channel
                      +  returning after a break    about a third
```

Joined to each user's history across the whole service, most of the growth turned out to be movement between channels. Net growth was rebuilt as new, plus returning, minus lost.

Channel growth is now reported net of switching, and acquisition counts only users new to the service.

> **The mistake: a definition scoped too narrowly.** "New", "active" and "churned" mean something different at channel, product and service level. State the scope with the number, and check it one level up.

---

## 6. Who actually needs a reminder?

![Bars: returns on their own 54%, depends on a rhythm 40%, goal reached 5%, never understood 1%](charts/finding-6.svg)

Reminder cost was spread across every retained user who might skip a month. Four questions, asked in order, sorted the base instead:

- **Did the account reach its goal?** Then leaving is the designed outcome, not churn. About one in twenty.
- **Did the user ever understand what it is for?** If not, it is an acquisition problem. About one in a hundred.
- **Do they come back after a quiet month without being asked?** More than half do. A reminder buys nothing.
- **Does their use depend on a regular rhythm that breaks when interrupted?** About two in five, and the only segment where a reminder had a measured lift.

Budget moved to the last group. About three in five retained users are left alone.

Two caveats travelled with the result: "comes back on their own" had not been A/B tested, and "goal reached" was inferred from behavior. The retained base itself was reconciled to the official figure first; a self-computed version came out 11% low and was dropped.

> **The mistake: treating every lapse as risk.** Some inactivity is how the product is used. Separate natural pauses from real drop-off before spending on either.

---

## What the six have in common

- The first reading was never wrong arithmetic. It was the right number answering a slightly different question.
- Each was caught by one more cut: by role, by behavior, by source, by scope.
- Each conclusion shipped with what would prove it wrong, and with an experiment where it claimed a cause.
