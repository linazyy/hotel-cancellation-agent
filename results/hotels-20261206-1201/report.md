# Cancellation report: `data/raw/hotels.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 11 points: 10 accepted and fixed, 0 rejected, 1 still uncertain.

C7: the "without duplicates" results use a duplicate definition that includes excluded columns, among them the outcome-recorded `reservation_status` and `reservation_status_date`; before acting on any flag that depends on keeping duplicates, check in the reservation system whether repeated rows are separate rooms of one group booking.

**Not sure:** whether no-shows are coded as cancelled (`is_canceled` = 1); confirm how the export codes a no-show.

**Not sure:** whether the Non Refund deposit code records what was actually charged (99.4% of these bookings cancel); ask the reservations team what the code means, especially for group business, before changing deposit policy.

**Not sure:** whether the previous-cancellations count is known at booking time for group rows (1 previous cancellation cancels at 94.4%, 58.4% of it Non Refund); check how the count is filled in before running action 2.

## Summary for the manager

- **Overall:** 37.1% of the 119,204 bookings analysed were cancelled (95% CI 36.8% to 37.3%), with 16,721,230 in the file's currency (assumed EUR) of booked revenue on cancelled bookings. More than a quarter of rows (31,980, 26.8%) are exact copies of an earlier row; without them the rate is 27.5%.
- **Top 3 high-risk segments by revenue at risk** (money at stake, which grows with size; not a ranking of how risky they are; segments overlap, so the amounts cannot be added):
  1. **No special requests** (special_requests_bin = 0): 47.8% cancelled, 11,517,948 in the file's currency (assumed EUR). **This flag depends on keeping duplicates**: without them it is not flagged (33.3% against 27.5% overall).
  2. **Lead time 181-365 days**: 55.5% cancelled, 4,419,447 in the file's currency (assumed EUR). Holds with and without duplicates, and in the adjusted check (+8.0 pp).
  3. **Non Refund deposit**: 99.4% cancelled, 3,598,937 in the file's currency (assumed EUR). Holds with and without duplicates, and in the adjusted check (+65.4 pp); but see the deposit trap below.
- **Theory verdict:** not falsified on all rows (long lead times are high-risk; 1 and 2+ special requests are low-risk). Without duplicates it becomes **inconclusive** [Uncertain: C7]: the long-lead-time result (H1) holds, the special-requests result (H2) does not.
- **Deposit trap:** Non Refund bookings cancel at 99.4% against 28.4% for No Deposit, but they are booked by a different mix of customers (62.9% Groups market segment, median lead time 183 days against 57, and 92.9% duplicate rows). This gap does not show that asking for a non-refundable deposit makes guests cancel; it mostly reflects who books on these terms. I am not sure the deposit field records what was actually charged.
- **First action to test:** a reconfirmation contact for bookings with a lead time of 181-365 days, sent to a random half, with the other half as a control (see Actions). This target holds with and without duplicates.
- **Flags that depend on keeping duplicates** [Uncertain: C7]**:** among high-risk segments, no special requests, market segment Groups, meal FB and 2+ previous cancellations; among low-risk segments, 1 and 2+ special requests. Without duplicates, adr >200 and party size 4+ also become high-risk, and customer type Contract and market segment Offline TA/TO become low-risk. Lead time 181-365 and >365, Non Refund and 1 previous cancellation hold either way.

## Data used

Rows analysed: **119,204** after the filters below. No-shows are assumed to be coded as cancelled (`is_canceled` = 1), as the contract requires; I am not sure of this, and it was not checked, because the only column that names no-shows (`reservation_status`) is excluded as leakage. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: none.

| Standard field | Your column |
|---|---|
| is_canceled | `is_canceled` (cancelled = [1]) |
| hotel | `hotel` |
| lead_time | `lead_time` |
| deposit_type | `deposit_type` |
| market_segment | `market_segment` |
| distribution_channel | `distribution_channel` |
| customer_type | `customer_type` |
| is_repeated_guest | `is_repeated_guest` |
| previous_cancellations | `previous_cancellations` |
| previous_bookings_not_canceled | `previous_bookings_not_canceled` |
| meal | `meal` |
| special_requests | `total_of_special_requests` |
| arrival_month | `arrival_date_month` |
| adr | `adr` |
| weekend_nights | `stays_in_weekend_nights` |
| week_nights | `stays_in_week_nights` |
| adults | `adults` |
| children | `children` |
| babies | `babies` |

Columns **not used**:

| Column | Why | Reason |
|---|---|---|
| `country` | leakage | excluded as a precaution: a guest's nationality is often only confirmed at check-in, so it may be recorded differently for guests who never arrive |
| `assigned_room_type` | leakage | assigned at check-in, so only complete for guests who arrived |
| `required_car_parking_spaces` | leakage | excluded as a precaution: parking is often recorded or confirmed at arrival, so it may be filled in only for guests who arrive |
| `reservation_status` | leakage | records the outcome itself (Canceled / Check-Out / No-Show) |
| `reservation_status_date` | leakage | date of the final status, known only after the outcome |
| `booking_changes` | post-booking | can be updated after booking, up to the cancellation or arrival |
| `days_in_waiting_list` | post-booking | measured until confirmation, may be updated after booking |

Row filters (each printed by `clean.py`):

| Step | Before | After | Removed | Reason |
|---|---|---|---|---|
| load | 119,390 | 119,390 | 0 | read 32 non-personal columns from hotels.csv |
| outcome_missing | 119,390 | 119,390 | 0 | outcome is missing |
| party_missing | 119,390 | 119,386 | 4 | missing value in adults, children, babies |
| party_zero | 119,386 | 119,206 | 180 | booking has 0 guests (adults + children + babies = 0) |
| adr_invalid | 119,206 | 119,205 | 1 | adr is missing or negative |
| adr_extreme | 119,205 | 119,204 | 1 | adr above 5000 per night (data error) |
| lead_time_invalid | 119,204 | 119,204 | 0 | lead time missing or negative |

## Other columns in your data

- `arrival_date_year`: not analysed; could be added to the contract after checking it is known at booking time.
- `arrival_date_week_number`: not analysed; could be added to the contract after checking it is known at booking time.
- `arrival_date_day_of_month`: not analysed; could be added to the contract after checking it is known at booking time.
- `reserved_room_type`: not analysed; could be added to the contract after checking it is known at booking time.
- `agent`: not analysed; could be added to the contract after checking it is known at booking time.
- `company`: not analysed; could be added to the contract after checking it is known at booking time.

## Overall cancellation rate

**37.1%** of bookings were cancelled (44,194 of 119,204; 95% CI 36.8% to 37.3%). Booked revenue on cancelled bookings (adr x nights, before any rebooking): **16,721,230** in the file's currency (assumed EUR).

Decision rule: a segment is **high-risk** if its rate is at least 10 pp above the overall rate and its 95% CI lies above it; **low-risk** is the mirror image; segments with fewer than 400 bookings are **too small to judge**. 68 segments tested: 8 high-risk, 15 low-risk, 41 not flagged, 4 too small to judge.

## High-risk segments, ranked by revenue at risk

| Rank | Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|---|
| 1 | special_requests_bin = 0 | 70,199 | 47.8% | 47.4% to 48.1% | +10.7 pp | 11,517,948 | 37.6% | +18.0 pp [+17.5, +18.4]; holds: yes | not flagged |
| 2 | lead_time_bin = 181-365 | 21,533 | 55.5% | 54.8% to 56.1% | +18.4 pp | 4,419,447 | 48.0% | +8.0 pp [+7.3, +8.6]; holds: yes | high-risk |
| 3 | deposit_type = Non Refund | 14,586 | 99.4% | 99.2% to 99.5% | +62.3 pp | 3,598,937 | 92.9% | +65.4 pp [+64.8, +66.0]; holds: yes | high-risk |
| 4 | market_segment = Groups | 19,790 | 61.1% | 60.4% to 61.8% | +24.0 pp | 2,800,544 | 75.1% | +2.2 pp [+1.2, +3.2]; holds: yes | not flagged |
| 5 | previous_cancellations_bin = 1 | 6,048 | 94.4% | 93.8% to 95.0% | +57.4 pp | 1,289,955 | 76.8% | +57.9 pp [+57.1, +58.8]; holds: yes | high-risk |
| 6 | lead_time_bin = >365 | 3,147 | 67.7% | 66.0% to 69.3% | +30.6 pp | 355,836 | 82.1% | +7.4 pp [+5.1, +9.6]; holds: yes | high-risk |
| 7 | meal = FB | 798 | 59.9% | 56.5% to 63.2% | +22.8 pp | 177,990 | 54.9% | +9.4 pp [+5.8, +13.0]; holds: yes | too small to judge |
| 8 | previous_cancellations_bin = 2+ | 431 | 52.9% | 48.2% to 57.6% | +15.8 pp | 52,089 | 36.0% | +37.5 pp [+32.7, +42.3]; holds: yes | too small to judge |

The rank is by revenue at risk: the money at stake, which grows with a segment's size. It is **not** a ranking of how risky a segment is; for that, compare the "vs overall" column.

Adjusted check (logit; HC1 robust errors; average marginal effect of the segment indicator (statsmodels)): 23 of 23 fits converged. It holds every other characteristic equal; it is associational, not causal. To let the model converge, these control levels were merged into their characteristic's most common level, in the model only: distribution_channel=Other (n 1, 0.0% cancelled) into TA/TO.

**Who books the high-risk segments** (`flag_composition.csv`; the segment's own characteristic is left blank):

| Segment | Bookings | Top market segment | Top distribution channel | Top customer type | Top deposit type | Median lead time (days) |
|---|---|---|---|---|---|---|
| special_requests_bin = 0 | 70,199 | Online TA 29.5% | TA/TO 78.5% | Transient 70.2% | No Deposit 79.1% | 78 |
| lead_time_bin = 181-365 | 21,533 | Online TA 34.7% | TA/TO 91.6% | Transient 61.3% | No Deposit 73.8% | 247 |
| deposit_type = Non Refund | 14,586 | Groups 62.9% | TA/TO 93.6% | Transient 88.5% |  | 183 |
| market_segment = Groups | 19,790 |  | TA/TO 86.4% | Transient-Party 53.6% | No Deposit 53.0% | 162 |
| previous_cancellations_bin = 1 | 6,048 | Groups 53.5% | TA/TO 87.5% | Transient 53.5% | Non Refund 58.4% | 243 |
| lead_time_bin = >365 | 3,147 | Groups 67.0% | TA/TO 96.7% | Transient 58.2% | Non Refund 59.3% | 422 |
| meal = FB | 798 | Groups 60.8% | TA/TO 69.2% | Transient 68.5% | No Deposit 63.2% | 111 |
| previous_cancellations_bin = 2+ | 431 | Corporate 32.0% | Corporate 44.8% | Transient 81.0% | No Deposit 73.5% | 20 |

**Overlap between high-risk segments** (`flag_overlap.csv`; pairs where at least 25% of A is also in B):

| Segment A | Bookings in A | Segment B | Share of A in B |
|---|---|---|---|
| deposit_type = Non Refund | 14,586 | special_requests_bin = 0 | 99.8% |
| market_segment = Groups | 19,790 | special_requests_bin = 0 | 92.1% |
| previous_cancellations_bin = 1 | 6,048 | special_requests_bin = 0 | 88.7% |
| meal = FB | 798 | special_requests_bin = 0 | 84.6% |
| lead_time_bin = >365 | 3,147 | special_requests_bin = 0 | 79.0% |
| lead_time_bin = >365 | 3,147 | market_segment = Groups | 67.0% |
| lead_time_bin = 181-365 | 21,533 | special_requests_bin = 0 | 66.9% |
| deposit_type = Non Refund | 14,586 | market_segment = Groups | 62.9% |
| previous_cancellations_bin = 2+ | 431 | special_requests_bin = 0 | 61.7% |
| meal = FB | 798 | market_segment = Groups | 60.8% |
| lead_time_bin = >365 | 3,147 | deposit_type = Non Refund | 59.3% |
| previous_cancellations_bin = 1 | 6,048 | deposit_type = Non Refund | 58.4% |
| previous_cancellations_bin = 1 | 6,048 | lead_time_bin = 181-365 | 55.4% |
| previous_cancellations_bin = 1 | 6,048 | market_segment = Groups | 53.5% |
| market_segment = Groups | 19,790 | deposit_type = Non Refund | 46.3% |
| deposit_type = Non Refund | 14,586 | lead_time_bin = 181-365 | 38.5% |
| previous_cancellations_bin = 2+ | 431 | lead_time_bin = 181-365 | 37.4% |
| meal = FB | 798 | deposit_type = Non Refund | 36.8% |
| market_segment = Groups | 19,790 | lead_time_bin = 181-365 | 35.2% |
| lead_time_bin = 181-365 | 21,533 | market_segment = Groups | 32.3% |
| previous_cancellations_bin = 2+ | 431 | deposit_type = Non Refund | 26.5% |
| lead_time_bin = 181-365 | 21,533 | deposit_type = Non Refund | 26.1% |
| special_requests_bin = 0 | 70,199 | market_segment = Groups | 26.0% |
| previous_cancellations_bin = 2+ | 431 | market_segment = Groups | 25.5% |

The smaller high-risk segments (Non Refund, Groups, lead time >365, 1 previous cancellation, meal FB) overlap heavily: almost every Non Refund booking (99.8%) and most Groups bookings (92.1%) also have no special requests, and the Groups market segment makes up 62.9% of Non Refund, 67.0% of lead time >365, 60.8% of meal FB and 53.5% of 1 previous cancellation (`flag_overlap.csv`). The two largest flags are different: no special requests and lead time 181-365 are mostly No Deposit bookings (79.1% and 73.8%), their top market segment is Online TA (29.5% and 34.7%), and only 26.0% and 32.3% of them are Groups (`flag_composition.csv`, `flag_overlap.csv`). The customer-type column also points the other way: in Non Refund the top customer type is Transient (88.5%), not Group, so "group bookings" in the market-segment sense are not the same as the Group customer type (`flag_composition.csv`). Nearly all of these segments come through the TA/TO channel (69.2% to 96.7%), except 2+ previous cancellations, whose top channel is Corporate (44.8%). In the adjusted check all 8 high-risk flags hold, but market segment Groups shrinks sharply (raw gap vs the rest of the bookings +28.8 pp, adjusted +2.2 pp), so most of its raw gap is shared with the other characteristics it travels with; lead time >365 shrinks too (raw gap vs the rest +31.4 pp, adjusted +7.4 pp) (`adjusted.csv`). That travel agents and tour operators book blocks they later release is a possible reading, not checked.

The 1-previous-cancellation segment cancels at 94.4%, and 58.4% of it is Non Refund. I am not sure that the previous-cancellations count is known at booking time for these rows: if a group block is entered as many rows, earlier rows of the same block could count as "previous cancellations" of later ones.

![Flagged segments](fig_segments.png)

## Low-risk segments

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| previous_bookings_not_canceled_bin = 1 | 1,538 | 5.1% | 4.1% to 6.4% | -31.9 pp | 19,788 | 3.9% | -9.0 pp [-12.1, -5.9]; holds: yes | low-risk |
| previous_bookings_not_canceled_bin = 2+ | 2,074 | 5.8% | 4.9% to 6.9% | -31.2 pp | 18,165 | 0.7% | -23.3 pp [-24.8, -21.9]; holds: yes | low-risk |
| lead_time_bin = 0-7 | 19,632 | 9.6% | 9.2% to 10.0% | -27.5 pp | 449,353 | 7.3% | -17.8 pp [-18.3, -17.3]; holds: yes | low-risk |
| customer_type = Group | 574 | 10.1% | 7.9% to 12.8% | -27.0 pp | 17,325 | 5.7% | -6.3 pp [-10.2, -2.5]; holds: yes | low-risk |
| market_segment = Complementary | 728 | 12.2% | 10.0% to 14.8% | -24.8 pp | 270 | 4.9% | +13.6 pp [+8.8, +18.5]; holds: reverses | low-risk |
| is_repeated_guest = Yes | 3,754 | 14.7% | 13.6% to 15.8% | -22.4 pp | 100,298 | 10.4% | -5.4 pp [-8.8, -2.0]; holds: yes | low-risk |
| market_segment = Direct | 12,581 | 15.4% | 14.7% to 16.0% | -21.7 pp | 993,386 | 6.4% | -7.4 pp [-9.3, -5.5]; holds: yes | low-risk |
| distribution_channel = Direct | 14,610 | 17.5% | 16.9% to 18.1% | -19.6 pp | 1,140,859 | 11.3% | -6.1 pp [-8.0, -4.2]; holds: yes | low-risk |
| market_segment = Corporate | 5,282 | 18.8% | 17.7% to 19.8% | -18.3 pp | 196,383 | 20.5% | -3.0 pp [-5.1, -0.9]; holds: yes | low-risk |
| special_requests_bin = 2+ | 15,825 | 21.2% | 20.5% to 21.8% | -15.9 pp | 1,668,567 | 8.6% | -11.3 pp [-11.8, -10.8]; holds: yes | not flagged |
| adr_bin = 0-50 | 11,830 | 21.3% | 20.5% to 22.0% | -15.8 pp | 354,308 | 18.0% | -2.0 pp [-3.0, -1.1]; holds: yes | low-risk |
| special_requests_bin = 1 | 33,180 | 22.0% | 21.6% to 22.5% | -15.0 pp | 3,534,715 | 12.7% | -10.8 pp [-11.2, -10.4]; holds: yes | not flagged |
| distribution_channel = Corporate | 6,651 | 22.1% | 21.1% to 23.1% | -15.0 pp | 286,209 | 23.9% | +1.2 pp [-0.8, +3.2]; holds: no (CI includes 0) | low-risk |
| meal = Undefined | 1,169 | 24.5% | 22.1% to 27.0% | -12.6 pp | 110,076 | 57.9% | -8.0 pp [-10.2, -5.8]; holds: yes | low-risk |
| customer_type = Transient-Party | 25,083 | 25.4% | 24.9% to 26.0% | -11.6 pp | 1,488,677 | 53.4% | -6.5 pp [-7.2, -5.8]; holds: yes | low-risk |

Flags whose adjusted check converged but does **not** hold once the other characteristics are held equal: distribution_channel = Corporate (+1.2 pp [-0.8, +3.2]; holds: no (CI includes 0)); market_segment = Complementary (+13.6 pp [+8.8, +18.5]; holds: reverses).

## Too small to judge

deposit_type = Refundable (n = 162), market_segment = Aviation (n = 235), distribution_channel = GDS (n = 193), distribution_channel = Other (n = 1)

## Theory and hypotheses

Theory, tested descriptively, not causally: bookings with more uncertainty about the stay are expected to cancel more often; bookings that show more commitment are expected to cancel less often. A hypothesis is supported only if every bin in its range gets the expected flag. The theory verdict uses H1 and H2 only: not supported if both fail; not falsified if neither fails and at least one is supported; otherwise inconclusive, including a mixed result (too small to judge does not count as failure). H3a and H3b are two signs of one idea (past behaviour, both from the customer's profile), not independent evidence.

| H | Hypothesis | Expected | Bin | Bookings | Cancel rate | Bin verdict | Result |
|---|---|---|---|---|---|---|---|
| H1 | lead time 181-365 and >365 days | high-risk | 181-365 | 21,533 | 55.5% | high-risk | **supported** |
| H1 | lead time 181-365 and >365 days | high-risk | >365 | 3,147 | 67.7% | high-risk | **supported** |
| H2 | 1 and 2+ special requests | low-risk | 1 | 33,180 | 22.0% | low-risk | **supported** |
| H2 | 1 and 2+ special requests | low-risk | 2+ | 15,825 | 21.2% | low-risk | **supported** |
| H3a | 1 and 2+ previous cancellations | high-risk | 1 | 6,048 | 94.4% | high-risk | **supported** |
| H3a | 1 and 2+ previous cancellations | high-risk | 2+ | 431 | 52.9% | high-risk | **supported** |
| H3b | 1 and 2+ previous bookings not cancelled | low-risk | 1 | 1,538 | 5.1% | low-risk | **supported** |
| H3b | 1 and 2+ previous bookings not cancelled | low-risk | 2+ | 2,074 | 5.8% | low-risk | **supported** |

**Theory verdict: not falsified (neither H1 nor H2 fails, and at least one is supported).**

On all rows, bookings made far ahead are associated with a higher cancellation rate and bookings with special requests with a lower one, which fits the idea that less settled bookings cancel more often; this is a pattern in the data, not proof of why. The verdict is fragile: without duplicate rows, 1 and 2+ special requests are no longer low-risk (22.4% and 20.4% against 27.5% overall), H2 is not supported and the verdict becomes inconclusive; only H1 holds either way. Past behaviour (H3a, H3b) lines up with the theory too, but 2+ previous cancellations is too small to judge without duplicates, and its rate then falls to 26.4% against 27.5% overall (276 bookings, `hypotheses_dedup.csv`), so its all-rows high-risk flag (52.9%) rests almost entirely on duplicate rows [Uncertain: C7].

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | top_customer_type | top_customer_type_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 104,456 | 28.4% | 57 | Online TA | 53.9% | TA/TO | 80.5% | Transient | 73.3% | 17.6% |
| Non Refund | Non Refund | 14,586 | 99.4% | 183 | Groups | 62.9% | TA/TO | 93.6% | Transient | 88.5% | 92.9% |
| Refundable | Refundable | 162 | 22.2% | 169 | Groups | 80.2% | Direct | 60.5% | Transient-Party | 81.5% | 34.0% |

Non Refund bookings cancel at 99.4% against 28.4% for No Deposit, but this gap does not show that asking for a non-refundable deposit makes guests cancel; it mostly reflects who books on these terms. The two groups are booked by different customers (`deposit_composition.csv`): the top market segment for Non Refund is Groups (62.9%) against Online TA (53.9%) for No Deposit; Non Refund bookings are made much further ahead (median 183 days against 57); and 92.9% of Non Refund rows are duplicates, against 17.6% of No Deposit rows. The customer-type column points the other way: Transient is the top customer type in both (88.5% and 73.3%). The adjusted check still finds a large gap (+65.4 pp) with the recorded characteristics held equal, but it cannot hold equal what is not recorded, such as how a tour operator's block contract works. A cancellation rate near 100% on non-refundable bookings is unusual; I am not sure the deposit field records what was actually charged to the guest, rather than a rate code attached to group blocks. Refundable has only 162 bookings, too small to judge. A fair test would compare deposit terms within the same kind of booking, tied to the flagged segments: for example, within TA/TO bookings with a lead time of 181-365 days (a flagged bin that holds either way), offer a random half non-refundable terms and the other half no-deposit terms, and compare cancellation rates and net revenue. This is a deposit-policy test; it sits next to the Non Refund action below, not in place of checking what the Non Refund code means.

## Robustness: main run and without duplicate rows, side by side

Of the 119,204 rows analysed, 31,980 (26.8%) are exact copies of an earlier row in the file. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them). A copy means the same value in every non-personal column of the file, including columns excluded from the analysis (among them the outcome-recorded columns `reservation_status` and `reservation_status_date`), which take part in this check only [Uncertain: C7]: without a booking ID, matching the whole row avoids merging different bookings that only look alike on the analysed columns. Sensitivity check: on the analysed columns alone, 37,181 rows would count as copies.

|  | Main run (all rows) | Without duplicates |
|---|---|---|
| Rows analysed | 119,204 | 87,224 |
| Overall cancellation rate | 37.1% | 27.5% |
| Segments high-risk / low-risk / not flagged / too small | 8 / 15 / 41 / 4 | 6 / 15 / 41 / 6 |
| H1 result | supported | supported |
| H2 result | supported | not supported |
| H3a result | supported | too small to judge |
| H3b result | supported | supported |
| Theory verdict | not falsified (neither H1 nor H2 fails, and at least one is supported) | inconclusive (mixed: one of H1, H2 is supported and the other fails) |

10 of 68 segment verdicts change without duplicates:

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| adr_bin = >200 | not flagged | high-risk | 38.4% | 37.6% |
| customer_type = Contract | not flagged | low-risk | 31.0% | 16.3% |
| market_segment = Groups | high-risk | not flagged | 61.1% | 27.1% |
| market_segment = Offline TA/TO | not flagged | low-risk | 34.3% | 14.8% |
| meal = FB | high-risk | too small to judge | 59.9% | 27.5% |
| party_size_bin = 4+ | not flagged | high-risk | 41.5% | 41.1% |
| previous_cancellations_bin = 2+ | high-risk | too small to judge | 52.9% | 26.4% |
| special_requests_bin = 0 | high-risk | not flagged | 47.8% | 33.3% |
| special_requests_bin = 1 | low-risk | not flagged | 22.0% | 22.4% |
| special_requests_bin = 2+ | low-risk | not flagged | 21.2% | 20.4% |

**Depend on keeping duplicates** [Uncertain: C7]**:** the high-risk flags for no special requests (the top segment by revenue at risk), market segment Groups, meal FB and 2+ previous cancellations; the low-risk flags for 1 and 2+ special requests; H2, H3a and the theory verdict (not falsified with duplicates, inconclusive without). Without duplicates, four other segments become flagged: adr >200 and party size 4+ (high-risk), customer type Contract and market segment Offline TA/TO (low-risk).

**Hold either way (with and without duplicates, and in the adjusted check):** high-risk lead time 181-365 and >365, Non Refund, and 1 previous cancellation; low-risk 1 and 2+ previous bookings not cancelled, lead time 0-7, customer type Group, repeated guest, market segment Direct, distribution channel Direct, market segment Corporate, adr 0-50, meal Undefined and customer type Transient-Party; H1 and H3b.

**Not listed as holding either way** although their verdict does not change without duplicates: distribution channel Corporate (adjusted check does not hold: +1.2 pp, CI includes 0) and market segment Complementary (adjusted check reverses: +13.6 pp).

The summary and actions rely mainly on flags that hold either way; the exceptions are the top segment by revenue at risk (no special requests) and the theory verdict, which both depend on keeping duplicates and are labelled as such.

## What this report does not show

These are links between booking characteristics and cancelling, not causes. The main alternative explanation for the top flags is who books them: Groups market-segment bookings make up a large share of Non Refund (62.9%), lead time >365 (67.0%) and 1 previous cancellation (53.5%) (`flag_overlap.csv`), so these flags may describe one kind of booking (group business, often duplicated rows) rather than several separate risks; that they are large blocks is a possible reading, not checked. The adjusted check holds the recorded characteristics equal, not unrecorded ones such as the contract terms of a block, the agent, or the reason for cancelling. Revenue at risk is booked revenue, not lost revenue: rooms that were resold are not netted out.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 68 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

1. **Reconfirmation for lead time 181-365 days** (holds with and without duplicates; adjusted check +8.0 pp). Who gets it: a random half of new bookings with a lead time of 181-365 days receive a reconfirmation message (with an easy option to release the room) some weeks before arrival; the other half get the usual process as a control. Measure: cancellation rate, how early cancellations happen (days before arrival), and resold room-nights. The same test can include lead time >365 days, which also holds either way.
2. **Guests with exactly 1 previous cancellation** (holds with and without duplicates; adjusted check +57.9 pp; 2+ previous cancellations is a separate segment that depends on keeping duplicates and is not targeted here). Who gets it: a random half of new bookings from guests with exactly 1 previous cancellation are asked to reconfirm or offered a flexible-rate alternative; the other half are the control. Measure: cancellation rate, booking conversion (whether the request loses bookings) and net revenue. Before running it, check how the previous-cancellations count is filled in for group blocks, since I am not sure it is known at booking time for those rows.
3. **Non Refund bookings** (deposit_type = Non Refund; holds with and without duplicates). Before any change to deposit policy, check with the reservations team what the Non Refund code means, since I am not sure it records what was charged. Then test: for a random half of new Non Refund bookings, ask the booker (93.6% come through TA/TO, `flag_composition.csv`) to confirm the final room count at a fixed date before arrival and release unconfirmed rooms back to sale; the other half follow current practice. This file has no booking ID, so the unit of randomisation (one reservation, with all rooms of a group reservation in the same arm) must be taken from the reservation system. Measure per booking: cancellation rate, rooms released early, rooms resold, and realised revenue per booked room; revenue per available room for the affected dates only as a secondary, date-level outcome, since both arms share those dates.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | The summary listed only flags that disappear without duplicates, not the four that appear only without them. | Summary, duplicates bullet | Accepted and fixed: the bullet now names adr >200 and party size 4+ (high-risk) and customer type Contract and market segment Offline TA/TO (low-risk), which are flagged only without duplicates. | If the duplicates are repeated records, two more high-risk segments exist that the main run does not flag. |
| C2 | "The high-risk segments are largely the same bookings" was overstated: the two largest flags are mostly No Deposit and mostly not Groups. | High-risk segments, text under the overlap table | Accepted and fixed: the sentence now limits the heavy overlap to the smaller flags and gives the No Deposit (79.1%, 73.8%) and Groups (26.0%, 32.3%) shares of the two largest. | No special requests and lead time 181-365 are not just group business; treat them as separate leads. |
| C3 | The shrinkage under adjustment compared a gap vs the overall rate with an adjusted gap vs the rest of the bookings. | High-risk segments, text under the overlap table | Accepted and fixed: the text now compares like with like, raw gap vs the rest +28.8 pp against adjusted +2.2 pp for Groups, and +31.4 pp against +7.4 pp for lead time >365 (`adjusted.csv`). | The Groups flag is mostly explained by the other recorded characteristics. |
| C4 | Without duplicates, 2+ previous cancellations falls to the overall rate, which the report did not say. | Theory and hypotheses, interpretation | Accepted and fixed: the text now gives 26.4% against 27.5% overall on 276 bookings (`hypotheses_dedup.csv`) and says the all-rows flag rests almost entirely on duplicate rows. | Do not act on the 2+ previous cancellations flag. |
| C5 | "Not evidence that deposits are linked to cancellations by themselves" was confusing: the gap is a link by definition. | Summary, deposit bullet; Deposit trap | Accepted and fixed: both places now say the gap does not show that asking for a non-refundable deposit makes guests cancel; it mostly reflects who books on these terms. | The Non Refund gap is a description of who books, not a reason to drop deposits. |
| C6 | The deposit "fair test" targeted unflagged bins (Online TA, lead 31-90). | Deposit trap, last sentence | Accepted and fixed: the test is now within TA/TO bookings with lead time 181-365 (a flagged bin that holds either way) and is labelled a deposit-policy test. | A deposit-terms test is possible, but on a flagged segment. |
| C7 | The duplicate definition uses columns excluded from the analysis, including outcome-recorded ones (`reservation_status`, `reservation_status_date`), and the report does not show the conclusions on the analysed columns alone. | Robustness, duplicate definition | Still uncertain: the definition now names the two outcome-recorded columns, but the "without duplicates" column is still computed on the full-row definition. The pipeline has no run on the analysed columns alone, so I cannot report one from the run's files; the critic's own substitute check is in `critic_recompute.json`. | Treat every "without duplicates" verdict as indicative. Before acting on a duplicate-dependent flag, find out from the reservation system whether repeated rows are separate rooms of one group booking. |
| C8 | "Groups-segment bookings through travel agents and tour operators" gave a joint share not in any run file. | What this report does not show | Accepted and fixed: the sentence now says "Groups market-segment bookings" with the shares from `flag_overlap.csv`, and the block reading is labelled as not checked. | The 62.9% / 67.0% / 53.5% shares are Groups only, not Groups and TA/TO together. |
| C9 | Action 3 targeted "Non Refund group blocks through TA/TO", a subset defined by a unit the file does not record. | Actions to test, action 3 | Accepted and fixed: the action now targets all Non Refund bookings and says the unit of randomisation must come from the reservation system, since the file has no booking ID. | Agree with reservations how a group reservation is identified before randomising. |
| C10 | Revenue per available room is shared by both arms on the same dates, so it cannot separate them. | Actions to test, action 3 | Accepted and fixed: the measures are now per booking (cancellation rate, rooms released early, rooms resold, realised revenue per booked room); revenue per available room is only a secondary, date-level outcome. | Judge the test on per-booking outcomes. |
| C11 | The report never said how no-shows are treated, although assumptions.md is unsure of it. | Data used; Read this first | Accepted and fixed: Data used now says no-shows are assumed to be coded as cancelled and that this was not checked; it is also a "Not sure" line in Read this first. | Confirm that no-shows are counted in `is_canceled` = 1. |

## Checks passed

- `validation.json`: passed, no errors; one warning: no currency in `mapping.json`, so money is labelled "in the file's currency (assumed EUR)".
- `source_check.json`: the source file is unchanged (same SHA-256 at the start and end of the run, 7c2ae42a7353...).
- `report_check.json`: passed after the critic review, with no untraceable numbers, no causal phrases, no structure problems and no critic-section problems.

## Assumptions

See `assumptions.md` in this folder.
