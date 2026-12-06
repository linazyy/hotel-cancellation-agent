# Hotel booking cancellation drivers (V1_renamed.csv)

**Bottom line:** 37% of the 20,000 bookings were cancelled (7,390, including 208 no-shows). That's about 39% of booked room revenue (2.79M of 7.22M, measured as nightly rate × nights). Three things drive most of it: one block of "Non-Refund" bookings that cancel almost every time, long booking windows, and online travel agent (OTA) bookings where the guest made no special requests.

## Main drivers

| Driver | Cancellation rate | Comparison | Share of bookings |
|---|---|---|---|
| **Non-Refund deposit** | **99.4%** | 28.3% with no deposit | 12% |
| Previous cancellation on record | 91.9% | 33.8% | 5% |
| Booked 181–365 days ahead | 55.3% | 9.6% when booked 0–7 days ahead | 18% |
| Portuguese (domestic) guests | 56.6% | 23.5% international | 41% |
| Waiting-list bookings | 60.4% | 36.2% | 3% |
| Groups segment | 60.1% | 15.5% Direct | 16% |
| City Hotel | 41.5% | 28.1% Resort | 66% |
| Online TA | 36.7% | 15–20% Direct / Corporate | 47% |
| No special requests | 47.6% | about 22% with one or more | 58% |
| Repeat guest | 14.5% | 37.7% new guests | 3% |

**1. The "Non-Refund" block is almost certainly not real guest demand.** A booking that can't be refunded should almost never cancel, yet 2,410 of these 2,430 did. They account for about a third of all cancellations and look like allotment holds (rooms a tour operator reserves in advance and later releases), or a coding error:
- 97% are Portuguese and 89% are at the City Hotel.
- 63% are Groups and 35% Offline travel agents, with agent 1 the biggest source.
- Their median booking window is 186 days, against 70 overall.
- They have virtually no special requests.

They also explain most of the Groups and City Hotel gaps. Among bookings with no deposit, Groups cancel at 26.5% and City vs Resort is only 30% vs 25%. About 56% of the "previous cancellation" bookings are also in this block, so that 92% figure is inflated too.

**2. The further ahead the booking, the more likely it cancels.** For no-deposit bookings, the rate rises steadily from 9% (0–7 days ahead) to 39% (181–365 days ahead).

**3. The biggest addressable problem is Online TA bookings with no special requests.** Online TA produces 62% of the cancelled revenue (1.73M). Within it:
- With no special request, 55% cancel; with one request, 28%.
- Booked more than 180 days ahead with no request, 77% cancel.
- Higher-priced OTA bookings cancel more (32% in the cheapest fifth vs 41% in the most expensive). That fits guests cancelling to rebook at a lower rate, though I haven't confirmed it.

**4. Domestic guests cancel more even after removing the deposit block.** Among no-deposit bookings it's 39% vs 23% for international guests, and within Online TA it's 45% vs 34%.

**5. A few agents carry most of the volume.** Agents 9 and 240 both cancel at 41% and together account for about 3,150 cancellations. Agents 1, 19, 3 and 37 cancel at 54–77%.

**6. Season and price matter little overall.** April–June runs at about 40–43% against 29–30% in January and November.

## What a revenue manager should do

1. **Audit the Non-Refund bookings first.** Check whether deposits were actually collected. If these are tour-operator holds, record them as allotments, forecast them separately from real demand, and enforce release dates and cancellation penalties in the contracts with agents 1, 19, 3 and 37. This one fix could remove about a third of the measured cancellation problem.
2. **Set overbooking limits by segment and booking window,** not one hotel-wide buffer. Long-lead Online TA bookings need much more cover than short-lead Direct or Corporate ones.
3. **Use cancellation policy based on how far ahead the booking is.** For no-deposit bookings made more than 30 days ahead, require a partial deposit or set a free-cancellation deadline 7–14 days before arrival. Offer a discounted non-refundable rate as an alternative.
4. **Move Online TA guests toward direct, committed bookings.** Offer direct-booking perks within the OTA rate-parity rules. Send pre-arrival messages at 60, 30 and 7 days that invite guests to add requests or reconfirm. Requests are a sign of intent, not a proven cause, so test this before relying on it.
5. **Tighten terms for domestic long-lead bookings** and for anyone with a prior cancellation. Reward repeat guests, who cancel at less than half the average rate.
6. **Build a cancellation score using only information known at booking** (booking window, deposit, segment, agent, country, requests, repeat status) to drive overbooking and deposit decisions.

## Caveats

- **Some columns are only filled in once the guest arrives, so they look like strong signals but can't predict anything.** Parking requested (0% cancel), assigned room different from booked (5.5%), and to a lesser extent booking changes all fall in this group, and `reservation_status` is the outcome itself. I left them out of the conclusions.
- **I couldn't confirm the drivers hold up independently of each other.** I tried a multivariate model, but the permission mode blocked the command. The findings rest on segment comparisons with the obvious overlaps (deposit, Online TA, booking window) checked by hand.
- **About 3,096 rows are exact duplicates.** There's no booking ID, so they may be genuine identical bookings; I kept them.
- **Rates are correlations.** The data covers 2015–2017 and the revenue figures are gross (rate × nights).

I didn't create any files.
