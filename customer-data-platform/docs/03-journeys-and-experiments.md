# 3. Journeys and experiments

## Install to sign-up

![Install to sign-up: wait 10 minutes, check sign-up, push 1, wait a day, push 2 and add to a retargeting audience, pop-up if the push was opened, exit on sign-up or after day 3](../assets/install-to-signup.svg)

A user who ignores two pushes is moved to paid retargeting instead of receiving a third push.

## Abandoned booking

![Abandoned booking: the app reports a paused session, the platform waits 3 minutes, creates a one-hour code in the admin portal and sends a push; tapping it applies the code to the order in progress](../assets/abandoned-booking.svg)

The code exists for one hour and one order only, so the discount is spent only on users who come back to finish the booking.

## New business user, first 30 days

The journey was designed from four questions answered with data first:

1. What benefits does a new account get, and what must the user do first (identity check, cash-on-delivery setup)?
2. What share of sign-ups reach a first order within 30 days, by tier?
3. How long from install to first order, by tier?
4. What do users do on day one and in week one?

| Group | Condition | Treatment |
|---|---|---|
| 1 | First order on day one | High potential: daily pushes on what matters to them (offers, cash on delivery) |
| 2 | First order in week one | Treatment driven by their app events |
| 3 | No order in week one | Welcome code by pop-up |

## Bulky cross-sell

| Entry segment | Condition |
|---|---|
| 1 | Used bulky 1-hour, never bulky 2-hour |
| 2 | Used bike 2-hour, 4-hour or economy, never bulky 2-hour |
| 3 | First bulky 2-hour order placed |

Touches on days 0, 1, 3, 5 and 7. Each step checks for an order on the target service and exits the user who placed one.

## A 2×2 test: the message or the discount?

The declining-users journey combines a message with a discount. If orders recover, which one did it? A plain A/B test cannot tell. We ran a 2×2.

**Audience**

- Stop-points down 99 to 100% in the last 30 days
- Gold tier
- More than 7 orders in the week before
- Reached the recipient-details screen, so the demand was real
- 440 users, split into four fixed static segments, excluding anyone in an earlier test

| Group | Discount | Message |
|---|---|---|
| 1 | No | No (control) |
| 2 | No | Yes |
| 3 | Yes | Yes |
| 4 | Yes | No |

**Reading it**

- Effect of the message alone: group 2 minus group 1.
- Effect of the discount alone: group 4 minus group 1.
- Whether they reinforce each other: (group 3 − group 4) − (group 2 − group 1).

The test ran for 7 days, measured on order value and order count. With about 110 users per group it can only detect large differences, so it was read as a direction for the next test, not a final answer.

The [published case study](https://insiderone.com/case-studies/ahamove/) reports the SME declining-orders journey, with segments on orders this month and vouchers used, push with voucher templates and A/B testing: 2× push CTR, 1,200 orders recovered in one month and a 30% churn recovery rate.
