# Hotel cancellation drivers: what links to high cancellation rates and what to do about it

The file has 20,000 bookings, and 37% of them were cancelled. The biggest factors are **non-refundable deposit bookings, how far ahead the booking was made, Online travel agent bookings, a guest's past cancellations, and two specific agents**. Bookings where the guest asked for something extra cancel about half as often.

## First: one column gives the answer away
`length_of_stay` is not the booked number of nights. It equals the status date minus the arrival date, so it is zero or negative for **all 7,390 cancellations**: the cancellation happened before arrival. `reservation_status` ("Canceled", "Check-Out", "No-Show") is simply the outcome in words. I left out both columns, along with `reservation_status_date` and `assigned_room_type`, which is set at check-in. In their place I used the booked nights (weekend nights plus week nights). Any model built on `length_of_stay` would look almost perfect and be useless.

## Driver 1: "Non-Refund" bookings cancel 99.4% of the time
There are 2,430 of these (12% of bookings), and they make up **33% of all cancellations**. That's the reverse of what a non-refundable rate should do. Their profile suggests they aren't ordinary guests:
- 97% come from Portugal (PRT).
- 98% are Groups or Offline travel agent/tour operator bookings, and one agent (ID 1) placed 707 of them.
- 89% are for the City Hotel.
- They are booked far ahead: a median of 186 days, against 57 for other bookings.
- They include almost no special requests, and 25% have a past cancellation.

This looks like blocks of rooms held by tour operators and then released, or a coding error in the deposit field. These bookings also make other factors look worse than they are. Once they're excluded:

| Rate | All bookings | Without Non-Refund |
|---|---|---|
| Groups | 60% | 27% |
| Guests from Portugal | 57% | 39% |
| Lead time over 365 days | 66% | 21% |
| City Hotel | 42% | 30% |

## Drivers among ordinary bookings (no deposit, 17,543 bookings, 28% cancel)

| Factor | High cancellation | Low cancellation |
|---|---|---|
| Lead time | 39% at 181–365 days | 9% at 0–7 days |
| Market segment | Online travel agent: 37% | Direct 15%, Corporate 16%, Offline travel agent 17% |
| Online travel agent × lead time | 52% at 181–365 days | 8% at 0–7 days |
| Customer type | Transient: 31% | Contract 21%, Transient-Party 22% |
| Country | Portugal: 39% | Everyone else: 23% |
| Guest cancelled before | 88% (n=414) | 27% |
| Agent | Agents 9 and 240: 41% (7,692 bookings) | Agents 7, 28, 14: 7–18% |

**Committed guests** (all bookings): cancellations fall from 48% with no special requests to about 22% with one or more. They fall from 41% with no booking changes to 15–20% with any. Repeat guests cancel at 15% against 38%, and bookings linked to a company at 20%.

**Little or no effect:** price per night (34–39% across all price bands), children, room type, and month (29–43%).

**Treat with care:** bookings with a parking request show **0% cancellations** (1,221 bookings). Parking is probably recorded at arrival, so it's likely another column that gives the answer away. Booking changes and special requests may also be added close to arrival, so they are better as signs that a guest is committed than as information available when the booking is made.

## What a revenue manager should do
1. **Check the Non-Refund group and agent blocks.** Find out whether deposits are actually being collected from agent 1 and the other Portuguese tour operators. Add release dates and penalties for unused rooms to those contracts, and keep these blocks out of the demand forecast as if they were firm bookings.
2. **Overbook according to lead time and channel.** Set separate overbooking limits for Online travel agent bookings made more than 90 days ahead (about 45–52% cancel) and for direct or corporate bookings made close to arrival (about 10–15%). Don't use one rate for the whole hotel.
3. **Require deposits from risky bookers.** Ask for a deposit or partial prepayment from guests with a past cancellation (88% cancel), and add stricter deposit terms to the contracts with agents 9 and 240.
4. **Move demand to direct booking.** Direct bookings cancel at less than half the Online travel agent rate. Use offers, loyalty perks and better rates to win repeat and long-lead guests.
5. **Get guests engaged before arrival.** Pre-arrival emails offering upgrades, parking or meals, plus a request to reconfirm on long-lead bookings, should both prompt commitment and flag likely cancellations early.
6. **Keep price out of it.** Cancellations barely change with price, so discounting or raising rates won't reduce them. Rely on deposit and cancellation terms.

**Limits:** these are rate comparisons by group, with the Non-Refund bookings separated out to remove their effect. They are not a model that adjusts for all factors at once. My attempt at a multi-factor model didn't run: the machine learning library isn't installed, and permission for the fallback script was denied. Some factors overlap (Portugal, Online travel agent and long lead time), so the separate effects shouldn't be added together. With permission I can fit an adjusted model, or a leak-free risk score that could be used when a booking is made.
