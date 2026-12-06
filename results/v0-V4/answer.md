I found five things that drive cancellations. In order of how much they matter: Non Refund group blocks from Portuguese agents, bookings from guests with a past cancellation, Online TA bookings made far in advance, domestic Portuguese guests, and guests who make no special requests. Overall, **37%** of the 20,000 bookings were cancelled (City Hotel 41.5%, Resort Hotel 28.1%). Those cancelled bookings account for about **39% of booked room revenue**.

I didn't use the guest names or emails; I dropped them as soon as I loaded the file. I also left out fields that only get filled in after booking, such as room reassignment, booking changes and parking requests. They look like strong predictors (for example, bookings with parking requested show 0% cancellation), but you can't use them to act in advance.

## What drives cancellations

**1. "Non Refund" bookings almost all cancel, and these numbers look wrong.**
- 2,430 bookings (12% of the total), with a **99.4% cancellation rate**. They make up **33% of all cancellations**.
- 97% are from Portugal, almost all are Groups or Offline TA/TO bookings, and none has a single special request. Agent 1 alone has 707 of them, and that agent cancels 72% of all its bookings.
- Real non-refundable rates shouldn't cancel this way. Most likely these are agent block-holds or speculative group allotments that are coded as non-refundable but don't actually charge anyone. I can't confirm that from this file.

**2. Guests who have cancelled before usually cancel again.**
- 92% cancel overall, and 82% still cancel on No Deposit bookings.
- Controlling for the other factors, they are **about 50 times more likely to cancel** than other guests (on the odds scale).

**3. Booking far ahead, especially through Online TAs.**

| Lead time | 0–7 days | 8–30 | 31–90 | 91–180 | 181–365 | 365+ |
|---|---|---|---|---|---|---|
| Cancellation rate | 10% | 27% | 38% | 44% | 55% | 66% |

- On No Deposit bookings with the other factors held constant, Online TA bookings are **5.3 times more likely to cancel** than direct bookings. Each extra 100 days of lead time makes a cancellation about 1.6 times more likely.
- Online TA bookings made more than 90 days ahead with no special requests cancel **67%** of the time (1,320 bookings).

**4. Domestic Portuguese guests:** 57% cancel overall, and they are 4.6 times more likely to cancel even after controlling for channel and lead time.

**5. Signs that a guest is committed to the stay:**
- **Each special request roughly halves the odds of cancelling.** Guests with no requests cancel 48%; guests with one or more cancel about 20%.
- Repeat guests cancel 15% (6% of the odds of first-timers).
- Corporate and Contract customers cancel less (20% and 32%).

**Minor or no effect:** the nightly rate barely matters (36–39% across all price bands). Bookings for April–June cancel the most (about 41–43%) and January and November the least (about 30%). Families with children cancel at about the same rate as everyone else.

## What a revenue manager should do

1. **Audit the Non Refund group blocks first.** Check whether deposits are actually being collected from Agent 1 and the other Portuguese group agents. Put in release dates, cut-off dates and attrition clauses. Until that's fixed, don't count these blocks as firm in the forecast; they account for a third of all lost bookings.
2. **Require a deposit or prepayment from guests with a past cancellation.** It's a small group (5% of bookings) and the cheapest rule to add.
3. **Tighten Online TA terms for bookings made more than 90 days ahead.** Shorten the free-cancellation window and push a discounted non-refundable rate at long lead times. Base overbooking on segment and lead time together, not on one hotel-wide rate.
4. **Contact guests before arrival.** Invite high-risk bookings to add requests or upgrades, or to reconfirm. Every request roughly halves the odds of cancelling. Use loyalty perks and direct-booking incentives to win repeat guests, who rarely cancel.
5. **Score every booking and use the score for overbooking.** A simple model built only on information known at booking time sorts No Deposit bookings well (it ranks a cancelling booking above a non-cancelling one 79% of the time on held-out data). The riskiest 10% cancel 70% of the time and the safest 10% cancel 3%. The top 20% contain 44% of No Deposit cancellations, so concentrate overbooking and reconfirmation there.
6. **Treat City Hotel separately.** After the other factors are accounted for, Resort Hotel bookings are about a third less likely to cancel, so City Hotel can support higher overbooking levels.

**Caveats:**
- These are associations, not proof of cause.
- Once names and emails are removed, 3,096 rows are exact duplicates. They could be genuine group bookings or duplicated records, and the names and emails look synthetic (example.com addresses).
- About 97% of cancellations are true cancellations and 3% are no-shows, so the actions above target cancellations rather than no-shows.

The analysis scripts are in `/private/tmp/claude-501/s/344648209218/scratchpad/` if you want to re-run them: `seg.py`, `seg2.py` and `logit.py`.
