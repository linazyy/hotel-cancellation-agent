I've finished the analysis. The file has 20,000 bookings across a City Hotel and a Resort Hotel, and 37% of them were cancelled. The cancellations come from two separate groups that need different fixes.

## Group 1: Portuguese group and wholesale blocks (very high rate, cancelled early)

| Segment | Guests from Portugal | Guests from elsewhere |
|---|---|---|
| Groups | **84%** cancelled (n=2,273) | 7% (n=1,026) |
| Offline TA/TO (traditional travel agents and tour operators) | **69%** (n=1,976) | 2% (n=2,047) |

- **These look like rooms held in bulk and then released, not individual guests changing their minds.** About half of them were cancelled in batches: at least 5 bookings with the same agent, the same arrival date and the same cancellation date. The median cancellation came 82 days before arrival.
- **A previous cancellation is the strongest single signal.** 92% of those bookings cancelled again, against 34% with none. It mostly belongs to the same blocks: 94% of these guests are Portuguese, 70% are 2015 bookings, and most are Groups or Offline TA/TO.
- **Very long lead times are mostly this group.** Bookings made more than a year ahead cancel at 65%. Remove the blocks and that falls to 2–11%.
- **Agent 1 alone** placed 1,231 bookings that were all group bookings, with a median lead time of 276 days, and 72% were cancelled.

## Group 2: Individual online travel agency bookings (largest revenue loss, cancelled late)

- Online travel agency bookings cancel at 36%, and the rate stays at 36% once Group 1 is removed. Of all the room revenue lost to cancellations, **62% came from this segment**, against 16% from Groups.
- Within this segment, bookings with **no special requests cancel at 55%**, compared with 24–28% for bookings with one or more.
- The rate rises with lead time and then levels off at about 30–34% once a booking is more than 30 days out.
- **These cancellations come late.** For bookings outside Group 1, about 43% of cancellations arrive within 30 days of the stay, when the room is harder to resell.
- The City Hotel cancels more than the Resort Hotel at every lead time (41.5% vs 28.1% overall).

## Signs a booking will stick

- The guest has stayed before without cancelling: 6% cancellation rate.
- The booking was made 7 days or less before arrival: 10%.
- The guest changed the booking at least once: 15%.
- The booking came in directly or through a corporate account: 15–20%.

I left out two fields that look predictive but can't be used. Guests who were given a different room cancelled at 5.5%, and guests who asked for parking at 0%. Both are only recorded when the guest arrives, so they're consequences of turning up, not predictors.

## What the revenue manager should do

1. **Plan on Groups and wholesale blocks shrinking.** Forecast Portuguese group and wholesale blocks at roughly 15–30% of the rooms held, not the full count. Add release dates 60–90 days before arrival and charges for unused rooms. Start the contract review with Agent 1.
2. **Ask for payment up front from guests who have cancelled before.** That means a deposit or a non-refundable rate only. Over 90% of them cancel again, so this costs very little in lost business.
3. **Protect online travel agency revenue by managing the late cancellations.**
   - Offer a discounted non-refundable rate for bookings made more than 30 days ahead.
   - Move the free-cancellation deadline earlier, for example to 7–14 days before arrival.
   - Send a reconfirmation message before the deadline.
4. **Prompt guests to state preferences after they book**, such as room, arrival time or extras. Bookings with requests cancel at about half the rate. That's a correlation, though, so test it with an A/B test before counting on it.
5. **Overbook each booking by its predicted risk instead of using one flat rate.** A simple model built from the fields above separates the bookings well:
   - It ranks them well (AUC 0.86), and its predicted rates closely match the real ones.
   - The 10% it rates riskiest cancelled 99% of the time; the 10% it rates safest cancelled 3% of the time.
   - The City Hotel and online travel agency bookings made more than 30 days ahead should carry the most overbooking.
6. **Shift repeat guests and direct bookers onto your own booking channel**, for example through loyalty perks. They are the most reliable demand you have.

## Caveats

- **The deposit type can't be confirmed.** The filename suggests these are no-deposit bookings, but the file has no deposit column. If the blocks really had no deposit, step 1 is more urgent.
- **The model hasn't been tested on new data.** I fitted and scored it on the same bookings, so the AUC is optimistic. It needs validating on bookings it hasn't seen before it's used for overbooking.
- **These are associations, not proven causes.** Only an experiment would show whether, say, special requests actually make people stay.
- **The lost-revenue figures are approximate.** "Lost revenue" here means the nightly rate times the number of nights, which totals $2.79M across cancelled bookings. It ignores rooms that were resold afterwards.

The analysis scripts are in /private/tmp/claude-501/s/421485079589/scratchpad/ (a.py, b.py, c.py).
