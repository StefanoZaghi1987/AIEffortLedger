# The chain of billing periods after a short month (2026-11)

Question: a subscription is charged each month from a day that a shorter month does not have, such as the 31st: does the
charge come back to that day in a month that has it, or does its day move for good? And a subscription bought on 29
February and charged each year: on which day is it charged in a common year, and does the day come back to the 29th in a
later leap year? Facts gathered on 2026-12-01 from the public documentation of ten systems, each page read again that
day; pages of three systems more, read that day, say nothing on the question; a quote is the text of the page as it
stands, with the marks of the page. Later changes to the specification are not reflected here.

## A charge each month: six systems where the day returns, or where the last day of the month is the rule

### 1. Stripe Billing — Set the subscription billing renewal date

Source, read 2026-12-01 (the page shows no date):
<https://docs.stripe.com/billing/subscriptions/billing-cycle>

> A monthly subscription with a billing cycle anchor date of January 31 bills the last day of the month closest to the
> anchor date, so February 28 (or February 29 in a leap year), then March 31, April 30, and so on.

### 2. Chargebee — Calendar Billing

Source, read 2026-12-01 (the page shows no date):
<https://www.chargebee.com/docs/billing/2.0/subscriptions/calendar-billing>

> For ‘End of the Month' cases, if a selected date is not present in a month (say, the 31st) for billing, then the
> preceding date is selected. The renewal shifts back to the original date in the subsequent month, if available.

> The renewal of the subscription will fall on Jan 31, February 28, March 31 and so on, i.e., the subscription will
> renew on the last day of the month.

### 3. Recurly — February End-of-Month Subscription Renewals (Short Month Behavior)

Source, read 2026-12-01 (the page shows no date; its metadata gives 2026-02-26 as the day of publication):
<https://support.recurly.com/hc/en-us/articles/46684925586708-February-End-of-Month-Subscription-Renewals-Short-Month-Behavior>

> For monthly subscriptions, when a subscription’s renewal date falls on a day that does not exist in the renewal month
> (for example, the 31st in February), Recurly bills on the last available day of that month.

> Important: The renewal date does not permanently change to the 28th. In March, the subscription returns to the
> original anchor date (when that date exists again).

### 4. Zuora — Customer account dates: Bill cycle day

Source, read 2026-12-01 (the page shows "Last updated: November 2, 2026"):
<https://docs.zuora.com/en/zuora-platform/system-management/additional-tenant-management-settings/dates-in-zuora/customer-account-dates-bill-cycle-day>

> Set the bill cycle day to `EOM` to enable end-of-month (EOM) billing.

> Zuora correctly calculates the last day of the month. For example, Zuora uses the 31st for January, 28th or 29th for
> February (depending on whether it is a leap year), and 30th for April.

### 5. Braintree — Subscription: Create

Source, read 2026-12-01 (the address redirects to the page of the Ruby SDK; the page shows no date):
<https://developer.paypal.com/braintree/docs/reference/request/subscription/create>

> A value of 31 tells the recurring billing engine to charge the subscription on the last day of the month, regardless
> of how many days are in the month.

### 6. Apple App Store — Auto-renewable subscription information

Source, read 2026-12-01 (the page shows no date):
<https://developer.apple.com/help/app-store-connect/reference/in-app-purchases-and-subscriptions/auto-renewable-subscription-information>

> If a one-month duration starts on a date that doesn’t occur in the next month, the trial ends on the last day of the
> next month, and reverts to the original date the next time that date occurs. For example, if someone subscribes on
> January 30, the next renewal date is February 28 (or February 29 in a leap year), and then March 30.

## A charge each month: one page where the day resets

### 7. Patreon — How membership billing works

Source, read 2026-12-01 (the page shows no date; its metadata gives 2026-10-08 as the day of publication):
<https://support.patreon.com/hc/en-us/articles/360002355991-How-membership-billing-works>

> However, if a member is being billed on the Nth day of each month but a subsequent month does not have N days in it,
> then the member is billed on the final day of that shorter month, and their billing day resets to that new day.

> For example, if a member joins on March 31st, they’ll be billed again on April 30th and then the 30th of each month
> thereafter.

## A charge each year, bought on 29 February: three pages that charge on 28 February in a common year

### 8. Arc XP Subscriptions — What is a subscription in Arc XP Subscriptions

Source, read 2026-12-01 (the page shows no date):
<https://dev.arcxp.com/subscriptions/sales/learn/what-is-a-subscription>

> Yearly: Renewal payment due date is set to the same day of each year. The only exception is when the initial purchase
> is completed on a leap year, February 29, all subsequent renewal payment due dates will be on February 28.

### 9. Pluralsight Help — Individual subscription renewal

Source, read 2026-12-01 (the page shows "Updated 2 months ago" and no date):
<https://help.pluralsight.com/hc/en-us/articles/24357221837588-Individual-subscription-renewal>

> If you have an yearly subscription, your subscription will renew each year on the date you signed up. Yearly
> subscriptions signed up on February 29 of a leap year will renew on February 28 on non-leap years.

### 10. Gingr Support — Membership Renewal (Reference)

Source, read 2026-12-01 (the page shows no date):
<https://support.gingrapp.com/hc/en-us/articles/33545662369805-Membership-Renewal-Reference>

> Renews on the same date each year. If a member buys on February 29th, the renewal moves to February 28th in years that
> are not leap years.

## The counts

1. Of the six systems charged each month, six show that the day returns, or its equivalent for the last day of the
   month: Stripe ("then March 31, April 30"), Chargebee ("shifts back to the original date in the subsequent month, if
   available"), Recurly ("returns to the original anchor date"), Apple ("reverts to the original date the next time
   that date occurs", "and then March 30"); Zuora and Braintree by the equivalent, the cycle day `EOM` or 31 kept and
   every month billed on its last day, "regardless of how many days are in the month".
2. Of the three pages charged each year, three charge on 28 February in a common year: Arc XP, Pluralsight, Gingr.
3. Whether the day comes back to 29 in a later leap year: one page of the three writes it, Arc XP, and it writes that
   the day does not come back ("all subsequent renewal payment due dates will be on February 28").

## What no primary source says

- The return to 29 in a later leap year: Pluralsight and Gingr write only the move to the 28th, "on non-leap years"
  and "in years that are not leap years"; a later leap year is not named. The monthly pages that mention February 29
  (Stripe, Chargebee, Recurly, Zuora, Apple) speak of the short month of a monthly cycle, not of a subscription bought
  on 29 February.
- A standard shared by several systems: no page read names a written standard or a shared specification. Recurly calls
  its rule "normal for calendar-based monthly billing"; Arc XP names another system, Vindicia, for the collection of a
  failed payment only.
- A reset that is undone: Patreon is the one page that describes a reset, and it says that the day stays on the new
  date, "the 30th of each month thereafter"; no page describes a day that comes back after a reset.
- Pages that say nothing on the question: the page of Paddle on a change of the billing date and the page of PayPal
  Subscriptions on the billing cycle, read that day, name no rule for a month that lacks the day; three primary pages
  of Google Play, read whole, name none.
  - Paddle — Change billing dates: <https://developer.paddle.com/build/subscriptions/change-billing-dates>
  - PayPal Subscriptions — Billing cycle: <https://developer.paypal.com/subscriptions/billing-cycle>
  - Google Play — About subscriptions: <https://developer.android.com/google/play/billing/subscriptions>
  - Google Play — Subscription lifecycle: <https://developer.android.com/google/play/billing/lifecycle/subscriptions>
  - Google Play — Cancel, pause, or change a subscription: <https://support.google.com/googleplay/answer/7018481>
