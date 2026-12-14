# 2. Lifecycle architects

An **architect** is an automated journey: a segment rule that admits a user, a sequence of in-app and out-of-app touches, and a check between touches that decides whether the user moves on, gets a follow-up, or exits.

## Persona, stage, treatment

Every journey was planned on one grid before anything was built.

- **Persona** is what we know about the user: the five data groups of the [datamart](01-cdp-datamart.md).
- **Stage** is where the user is in the customer lifecycle.
- **Treatment** is what we do at that stage.

| Stage | Situation | Treatment |
|---|---|---|
| Passive | Abandoned sign-up; opened the app without signing up | Completion reminder by messaging app |
| Onboarding and first order | Identity verification pending; first five orders in the first 30 days | Prompt to finish verification · milestone promotions for new users · offers to try another service line |
| Order process | Failed order attempt; order completed | Real-time support · time-limited offer · live order-tracking widget |
| After order | Rating the order and the driver; subscription | Rating widget and reminder · reward after rating · add-on suggestions · subscription offer |
| Loyalty | Usage growth, gamification, birthdays | Community for top business users · subsidies on peak days · premium gifts · milestone rewards |
| Inactive | Recently inactive; long inactive | Reminder of current schemes · personal outreach · return incentives |

## The 15 journeys

| # | Stage | Journey | Who enters | What they get | Owner |
|---|---|---|---|---|---|
| 1 | Passive | Install to sign-up | Installed 10 minutes ago, no account, push allowed | Push to finish sign-up, re-checked daily for 3 days | Business, marketing |
| 2 | Onboarding | Bike leads | New lead: signed up exactly 7 days ago, no order · Old lead: signed up over 30 days ago, no order | New: push or pop-up, a second layer 3 to 7 days later if still no order · Old: a touch and a re-check every 3 days | Business, marketing |
| 3 | Onboarding | Truck sign-ups | Signed up, no truck order | Push or pop-up from day 1 | Business, marketing |
| 4 | Order process | Abandoned booking | Business user leaves the booking flow with no code applied | After 3 minutes: push and a flat discount code valid for one hour, applied automatically on tap | CRM |
| 5 | After order | Bulky, 1-hour | Uses instant delivery, never bulky | Touches on days 3, 5 and 7 | Marketing, business |
| 6 | After order | Bulky, 2-hour | Used bulky 1-hour, or bike 2-hour, 4-hour or economy, never bulky 2-hour | Touches on days 0, 1, 3, 5 and 7; exit on first bulky 2-hour order | Marketing, business |
| 7 | After order | Bulky cancellation survey | Cancelled a bulky order | Short survey on why | Marketing |
| 8 | After order | Food AI cross-sell | Uses delivery only, the food app only, or both | New users acquired outside the app by messaging app; existing users by push | Marketing |
| 9 | After order | Economy truck | Truck users who never tried economy truck | Cross-sell journey | Business |
| 10 | After order | Intercity | First intercity order | Follow-up against early churn | Business |
| 11 | Loyalty | Non-subscribers | Never subscribed: heavy code users, and users whose codes failed to apply | Subscription offer | Business |
| 12 | Loyalty | Subscription active and lapsed | Current or recently expired subscribers | Benefits reminder, renewal nudges | Business |
| 13 | Loyalty | Bike to business account | Bike users from order 1 to order 5 | Journey toward a business account | Business |
| 14 | Loyalty | Truck to business account | Truck users from order 1 to order 3 | Journey toward a business account | Business |
| 15 | Re-engage | Declining to uninstall | Order count down 10% or more | Offer sized to the size of the drop, before the user deletes the app | CRM, business |

Not all 15 were live at the same time; some were designed and queued behind the data they needed.

## Why journeys instead of campaigns

A campaign asks "who should get this message today". A journey asks "what should happen next for this user, and what if they ignore it". The difference shows in three places:

1. **Entry is a rule, not a list.** A user enters the moment they match, on whatever day that is.
2. **Every touch has a check after it.** Users who convert leave; users who do not get the next step or move to a different channel.
3. **Exit is defined.** A user is never left in a journey that no longer applies to them.
