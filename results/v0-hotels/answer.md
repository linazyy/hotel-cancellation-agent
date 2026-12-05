# What drives cancellations in hotels.csv

Of the 119,390 bookings (two hotels, 2015–2017), **37% were cancelled**. Cancelled stays add up to about 16.7M in room revenue (nightly rate × nights), against 26.0M from stays that went ahead. That figure is rough: it counts duplicate rows and uses quoted rates.

## Read this first: the top-ranked driver is a data artefact

On a simple ranking, "Non Refund" deposit comes out on top with a **99.4%** cancellation rate. Paying in full upfront doesn't really make guests cancel 99% of the time. These 14,587 rows look like group room blocks held by tour operators and then released:
- 98% of them are exact duplicate rows (the rate across all bookings is 34%)
- 97% are from Portugal and 88% are at the City Hotel; they're mostly Groups or Offline travel-agent bookings
- They're booked a median 183 days ahead and almost never include a special request
- Most come from a few agents (agent 1 alone has 4,072)

This also inflates the "Groups" rate: it's 61% overall but **28%** once these rows are removed. So I ran the rest of the analysis on No Deposit bookings. I also left out fields that are only filled in at arrival, because they would show up as false "drivers":
- **Parking:** 0% cancellation, because parking is recorded when the guest arrives.
- **Assigned room type:** the room is assigned at check-in.
- **Country:** Portugal shows 57%, and it may be a default value for bookings that were cancelled. I couldn't confirm this from the data.

## The real drivers

These hold up in a regression that controls for the other factors, and after removing duplicate rows.

| Driver | Cancellation rate | Size | Notes |
|---|---|---|---|
| **Previous cancellations** | 63% (duplicates removed) vs 26% | Small: about 5% of bookings | Strongest single signal. Odds are about 60× higher after other factors are accounted for. |
| **Online travel agents (OTAs)** | 37% vs 15% for direct bookings | **47% of all cancellations, about 10M of the lost revenue** | 4× the odds of a direct booking, other factors equal. This is the biggest lever. |
| **Lead time (how far ahead it's booked)** | 9% for 0–7 days, rising to 52% for 6–12 months (OTA) | Applies to every booking | Each extra 100 days raises the odds about 1.5×. The effect is steepest for OTA bookings; Offline TA stays flat at about 19%. |
| **City Hotel** | 42% vs 28% at the Resort | 75% of cancellations | Still higher after controls (odds about 1.2×) |
| **Higher nightly rate** | 22% in the cheapest quarter, 35% in the most expensive | Modest | Guests with pricey bookings likely keep looking for a better deal |
| **Transient customers** (individual bookings) | 31% vs 20–22% for contract or group-party bookings | 83% of cancellations | |

**Signs a booking will go ahead:**
- Repeat guests: 15% cancel (odds 10× lower)
- Any special request: 22% vs 48% with none (odds 3.5× lower)
- Booking changes: bookings with changes cancel at 14–20%

The change count is partly recorded after booking, so treat it as a sign of engagement rather than a cause.

**When guests cancel:** about two-thirds of cancellations arrive more than 30 days before the stay, and only about 12% in the last week. That leaves time to resell most of the rooms.

## What a revenue manager should do

1. **Price OTA bookings made far ahead differently.** Offer a non-refundable or deposit rate at a 10–15% discount for OTA bookings made more than 30 days out. Tighten the free-cancellation cut-off for bookings made more than 90 days ahead.
2. **Overbook by segment and lead time, not with one hotel-wide buffer.** For example, allow for about 50% cancellations on OTA bookings made 6+ months ahead, but under 10% for bookings made within a week. Cancellations come early, so there's time to resell.
3. **Require a guarantee from guests who have cancelled before.** Ask for a card guarantee or deposit. It's a small group with a very high cancellation rate, so it's cheap to target.
4. **Renegotiate the group blocks.** Agents 1, 19, 3 and 37 cancel 58–73% of their bookings. Set release dates and penalties for unused rooms. Until their bookings are confirmed with names, don't count these "Non Refund" rooms as secure in forecasts. Also have the deposit field fixed in the booking system, since it's mislabelled.
5. **Get guests engaged after they book.** Send a pre-arrival email asking about room preferences, extras or arrival time, and a reminder 30 and 7 days out. Special requests and repeat stays are the strongest signs a guest will turn up. The causal effect isn't proven, but it's cheap to test with a controlled trial.
6. **Move guests to direct booking.** Use loyalty or best-rate benefits for direct bookings. Direct and repeat customers cancel at less than half the OTA rate.
7. **Build a cancellation risk score** from the fields known at booking time (lead time, channel, previous cancellations, customer type, rate, requests). Use it to drive overbooking and deposit rules, and keep the arrival-time fields out of it.

## Caveats

- 31,994 rows are exact duplicates. They're likely real multi-room bookings, but the file has no booking ID to check. Removing them lowers the overall rate to 27.5% and narrows most gaps, but every driver above keeps the same direction.
- This is observational data, so it shows which bookings to target, not proof that each action will cut cancellations. Test the policy changes (deposit rates, reminders) on a sample of bookings before rolling them out.

The analysis scripts are in `/private/tmp/claude-501/s/631596379541/scratchpad/` (a1.py, a2.py, a3.py).
