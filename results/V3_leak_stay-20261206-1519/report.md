# Cancellation report: `data/derived/variants/V3_leak_stay.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 6 points: 5 accepted and fixed, 0 rejected, 1 still uncertain.

- **C3:** the Non Refund adjusted estimate (+66.2 pp) may be unreliable because 2,415 of its 2,430 bookings were cancelled; before using its size, have an analyst refit it with a method that handles near-complete separation (for example a penalised logit), and rely only on its direction until then.
- **Not sure:** how this file records Non Refund cancellations (99.4% cancelled); check with the reservations team whether these rows are real guest cancellations or, for example, room blocks released by an agent, before acting on the deposit gap.
- **Not sure:** whether the 3,094 duplicate rows are separate rooms of one booking or repeated records; check a few in your reservation system, because the 0 special requests flag, the special-requests low-risk flags and the theory verdict depend on keeping them.
- **Not sure:** whether `length_of_stay` is the booked or the actual stay; check how it is filled in. It was left out as possible leakage, so this changes no result here, but it matters if anyone wants to use it later.

## Summary for the manager

- **Overall:** 36.9% of bookings were cancelled (7,379 of 19,973; 95% CI 36.3% to 37.6%). Without the 3,094 duplicate rows the rate is 30.3%, so how duplicates are read matters (see Robustness).
- **Top 3 high-risk segments by revenue at risk** (money at stake, which grows with size; not a ranking of riskiness):
  1. Bookings with **0 special requests**: 47.6% cancelled, 1,914,062 in the file's currency (assumed EUR) at risk. **This flag depends on keeping duplicates**: without them it is not flagged.
  2. **Lead time 181-365 days**: 55.3% cancelled, 747,661 in the file's currency (assumed EUR) at risk. High-risk with and without duplicates, and it holds in the adjusted check (+8.5 pp).
  3. **Non Refund deposit**: 99.4% cancelled, 581,911 in the file's currency (assumed EUR) at risk. High-risk with and without duplicates; the adjusted check points the same way (+66.2 pp), but 2,415 of its 2,430 bookings were cancelled (`segments.csv`), so the size of that estimate is fragile [Uncertain: C3]. 72.7% of its rows are duplicates and I am not sure how this file records these cancellations (see The deposit trap).
- **Theory verdict:** not falsified in the main run (long lead times cancel more, bookings with 1 or 2+ special requests cancel less), but it **depends on keeping duplicates**: without them it is inconclusive.
- **Deposit trap:** Non Refund bookings cancel far more often than No Deposit bookings (99.4% vs 28.3%). The two groups differ (Non Refund: 62.8% Groups market segment, median lead time 186 days vs 57, 72.7% duplicate rows vs 7.6%; but 88.0% Transient by customer type), and the gap remains after adjusting for the recorded characteristics [Uncertain: C3]. It is unexplained, not evidence that a deposit makes guests cancel: I am not sure how this file records these cancellations.
- **First action to test:** a randomised reconfirmation contact for bookings made 181-365 days ahead, a flag that holds with and without duplicates and in the adjusted check (see Actions to test).

## Data used

Rows analysed: **19,973** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: none.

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
| `length_of_stay` | leakage | a single total-stay column next to separate booked weekend and week nights: it may be the actual stay recorded at check-out (zero or short for guests who cancel), so it may be known only after the outcome |
| `booking_changes` | post-booking | can be updated after booking, up to the cancellation or arrival |
| `days_in_waiting_list` | post-booking | measured until confirmation, may be updated after booking |

Row filters (each printed by `clean.py`):

| Step | Before | After | Removed | Reason |
|---|---|---|---|---|
| load | 20,000 | 20,000 | 0 | read 33 non-personal columns from V3_leak_stay.csv |
| outcome_missing | 20,000 | 20,000 | 0 | outcome is missing |
| party_missing | 20,000 | 20,000 | 0 | missing value in adults, children, babies |
| party_zero | 20,000 | 19,974 | 26 | booking has 0 guests (adults + children + babies = 0) |
| adr_invalid | 19,974 | 19,973 | 1 | adr is missing or negative |
| adr_extreme | 19,973 | 19,973 | 0 | adr above 5000 per night in the file's currency (assumed EUR) (data error) |
| lead_time_invalid | 19,973 | 19,973 | 0 | lead time missing or negative |

## Other columns in your data

- `arrival_date_year`: not analysed; could be added to the contract after checking it is known at booking time.
- `arrival_date_week_number`: not analysed; could be added to the contract after checking it is known at booking time.
- `arrival_date_day_of_month`: not analysed; could be added to the contract after checking it is known at booking time.
- `reserved_room_type`: not analysed; could be added to the contract after checking it is known at booking time.
- `agent`: not analysed; could be added to the contract after checking it is known at booking time.
- `company`: not analysed; could be added to the contract after checking it is known at booking time.

## Overall cancellation rate

**36.9%** of bookings were cancelled (7,379 of 19,973; 95% CI 36.3% to 37.6%). Booked revenue on cancelled bookings (adr x nights, before any rebooking): **2,787,121** in the file's currency (assumed EUR).

Decision rule: a segment is **high-risk** if its rate is at least 10 pp above the overall rate and its 95% CI lies above it; **low-risk** is the mirror image; segments with fewer than 400 bookings are **too small to judge**. 67 segments tested: 6 high-risk, 10 low-risk, 41 not flagged, 10 too small to judge.

## High-risk segments, ranked by revenue at risk

| Rank | Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|---|
| 1 | special_requests_bin = 0 | 11,668 | 47.6% | 46.7% to 48.5% | +10.7 pp | 1,914,062 | 23.5% | +17.8 pp [+16.7, +18.9]; holds: yes | not flagged |
| 2 | lead_time_bin = 181-365 | 3,589 | 55.3% | 53.7% to 57.0% | +18.4 pp | 747,661 | 30.7% | +8.5 pp [+6.8, +10.1]; holds: yes | high-risk |
| 3 | deposit_type = Non Refund | 2,430 | 99.4% | 99.0% to 99.6% | +62.4 pp | 581,911 | 72.7% | +66.2 pp [+64.8, +67.6]; holds: yes | high-risk |
| 4 | market_segment = Groups | 3,295 | 60.2% | 58.5% to 61.8% | +23.2 pp | 448,730 | 51.0% | -0.2 pp [-2.6, +2.2]; holds: no (CI includes 0) | high-risk |
| 5 | previous_cancellations_bin = 1 | 1,007 | 95.0% | 93.5% to 96.2% | +58.1 pp | 225,355 | 56.2% | +59.2 pp [+57.4, +61.1]; holds: yes | high-risk |
| 6 | lead_time_bin = >365 | 536 | 65.5% | 61.4% to 69.4% | +28.5 pp | 58,558 | 55.8% | +7.6 pp [+2.3, +13.0]; holds: yes | too small to judge |

The rank is by revenue at risk: the money at stake, which grows with a segment's size. It is **not** a ranking of how risky a segment is; for that, compare the "vs overall" column.

Adjusted check (logit; HC1 robust errors; average marginal effect of the segment indicator (statsmodels)): 16 of 16 fits converged. It holds every other characteristic equal; it is associational, not causal. To let the model converge, these control levels were merged into their characteristic's most common level, in the model only: customer_type=Other (n 91, 13.2% cancelled) into Transient; deposit_type=Other (n 27, 22.2% cancelled) into No Deposit; distribution_channel=Other (n 31, 19.4% cancelled) into TA/TO; market_segment=Other (n 35, 22.9% cancelled) into Online TA; previous_cancellations_bin=2+ (n 81, 54.3% cancelled) into 0.

**Who books the high-risk segments** (`flag_composition.csv`; the segment's own characteristic is left blank):

| Segment | Bookings | Top market segment | Top distribution channel | Top customer type | Top deposit type | Median lead time (days) |
|---|---|---|---|---|---|---|
| special_requests_bin = 0 | 11,668 | Online TA 29.3% | TA/TO 78.1% | Transient 70.3% | No Deposit 79.0% | 78 |
| lead_time_bin = 181-365 | 3,589 | Online TA 35.0% | TA/TO 91.6% | Transient 61.1% | No Deposit 73.3% | 247 |
| deposit_type = Non Refund | 2,430 | Groups 62.8% | TA/TO 93.7% | Transient 88.0% |  | 186 |
| market_segment = Groups | 3,295 |  | TA/TO 86.6% | Transient-Party 54.3% | No Deposit 52.9% | 165 |
| previous_cancellations_bin = 1 | 1,007 | Groups 53.2% | TA/TO 86.9% | Transient 51.8% | Non Refund 59.0% | 258 |
| lead_time_bin = >365 | 536 | Groups 66.2% | TA/TO 95.9% | Transient 57.1% | Non Refund 56.3% | 423 |

**Overlap between high-risk segments** (`flag_overlap.csv`; pairs where at least 25% of A is also in B):

| Segment A | Bookings in A | Segment B | Share of A in B |
|---|---|---|---|
| deposit_type = Non Refund | 2,430 | special_requests_bin = 0 | 99.9% |
| market_segment = Groups | 3,295 | special_requests_bin = 0 | 91.4% |
| previous_cancellations_bin = 1 | 1,007 | special_requests_bin = 0 | 88.1% |
| lead_time_bin = >365 | 536 | special_requests_bin = 0 | 78.5% |
| lead_time_bin = >365 | 536 | market_segment = Groups | 66.2% |
| lead_time_bin = 181-365 | 3,589 | special_requests_bin = 0 | 66.0% |
| deposit_type = Non Refund | 2,430 | market_segment = Groups | 62.8% |
| previous_cancellations_bin = 1 | 1,007 | deposit_type = Non Refund | 59.0% |
| previous_cancellations_bin = 1 | 1,007 | lead_time_bin = 181-365 | 58.0% |
| lead_time_bin = >365 | 536 | deposit_type = Non Refund | 56.3% |
| previous_cancellations_bin = 1 | 1,007 | market_segment = Groups | 53.2% |
| market_segment = Groups | 3,295 | deposit_type = Non Refund | 46.3% |
| deposit_type = Non Refund | 2,430 | lead_time_bin = 181-365 | 39.3% |
| market_segment = Groups | 3,295 | lead_time_bin = 181-365 | 35.3% |
| lead_time_bin = 181-365 | 3,589 | market_segment = Groups | 32.4% |
| lead_time_bin = 181-365 | 3,589 | deposit_type = Non Refund | 26.6% |
| special_requests_bin = 0 | 11,668 | market_segment = Groups | 25.8% |

The high-risk flags overlap heavily, so they partly describe the same bookings rather than six separate risks: 99.9% of Non Refund bookings, 91.4% of Groups bookings and 88.1% of bookings with 1 previous cancellation also have 0 special requests, and 62.8% of Non Refund bookings and 66.2% of bookings made more than 365 days ahead are in the Groups market segment (`flag_overlap.csv`). Between 78.1% and 95.9% of each high-risk segment comes through the TA/TO channel (`flag_composition.csv`). The customer-type column points the other way from the market segment: Non Refund bookings are 62.8% Groups by market segment but 88.0% Transient by customer type, and Groups bookings are 54.3% Transient-Party, so "these are group bookings" is a possible reading, not checked. **market_segment = Groups does not hold in the adjusted check** (-0.2 pp [-2.6, +2.2]; holds: no): once the other characteristics are held equal, its higher rate is not distinguishable from zero, so I would not act on Groups as such; the other five high-risk flags hold (16 of 16 fits converged), though for Non Refund the size of the adjusted estimate is fragile because 2,415 of its 2,430 bookings were cancelled [Uncertain: C3]. The ranking puts 0 special requests first because it is the largest segment (11,668 bookings), not because it is the riskiest: Non Refund (99.4%) and 1 previous cancellation (95.0%) have the highest rates.

![Flagged segments](fig_segments.png)

## Low-risk segments

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| lead_time_bin = 0-7 | 3,257 | 9.4% | 8.5% to 10.5% | -27.5 pp | 65,196 | 2.4% | -18.8 pp [-20.1, -17.6]; holds: yes | low-risk |
| is_repeated_guest = Yes | 634 | 14.5% | 12.0% to 17.5% | -22.4 pp | 16,945 | 6.2% | -6.1 pp [-13.8, +1.6]; holds: no (CI includes 0) | low-risk |
| market_segment = Direct | 2,153 | 15.5% | 14.0% to 17.1% | -21.4 pp | 154,659 | 1.1% | -6.2 pp [-10.7, -1.6]; holds: yes | low-risk |
| distribution_channel = Direct | 2,496 | 17.3% | 15.9% to 18.8% | -19.6 pp | 174,555 | 4.1% | -7.5 pp [-12.1, -2.9]; holds: yes | low-risk |
| market_segment = Corporate | 880 | 20.0% | 17.5% to 22.8% | -16.9 pp | 34,145 | 9.5% | -0.7 pp [-6.0, +4.7]; holds: no (CI includes 0) | low-risk |
| adr_bin = 0-50 | 1,999 | 20.8% | 19.0% to 22.6% | -16.2 pp | 59,066 | 7.0% | -3.2 pp [-5.4, -1.0]; holds: yes | low-risk |
| special_requests_bin = 2+ | 2,639 | 21.3% | 19.8% to 22.9% | -15.6 pp | 266,480 | 2.0% | -11.4 pp [-12.7, -10.1]; holds: yes | not flagged |
| special_requests_bin = 1 | 5,666 | 22.2% | 21.2% to 23.3% | -14.7 pp | 606,580 | 5.3% | -10.6 pp [-11.7, -9.5]; holds: yes | not flagged |
| distribution_channel = Corporate | 1,107 | 22.7% | 20.3% to 25.2% | -14.3 pp | 45,741 | 12.1% | +1.2 pp [-3.5, +5.9]; holds: no (CI includes 0) | low-risk |
| customer_type = Transient-Party | 4,198 | 25.0% | 23.7% to 26.3% | -12.0 pp | 248,732 | 28.8% | -6.5 pp [-8.2, -4.7]; holds: yes | low-risk |

Flags whose adjusted check converged but does **not** hold once the other characteristics are held equal: market_segment = Groups (-0.2 pp [-2.6, +2.2]; holds: no (CI includes 0)); distribution_channel = Corporate (+1.2 pp [-3.5, +5.9]; holds: no (CI includes 0)); market_segment = Corporate (-0.7 pp [-6.0, +4.7]; holds: no (CI includes 0)); is_repeated_guest = Yes (-6.1 pp [-13.8, +1.6]; holds: no (CI includes 0)).

## Too small to judge

meal = FB (n = 124), meal = Undefined (n = 182), previous_cancellations_bin = 2+ (n = 81), customer_type = Other (n = 91), previous_bookings_not_canceled_bin = 1 (n = 260), previous_bookings_not_canceled_bin = 2+ (n = 332), deposit_type = Other (n = 27), distribution_channel = Other (n = 31), market_segment = Other (n = 35), market_segment = Complementary (n = 130)

## Theory and hypotheses

Theory, tested descriptively, not causally: bookings with more uncertainty about the stay are expected to cancel more often; bookings that show more commitment are expected to cancel less often. A hypothesis is supported only if every bin in its range gets the expected flag. The theory verdict uses H1 and H2 only: not supported if both fail; not falsified if neither fails and at least one is supported; otherwise inconclusive, including a mixed result (too small to judge does not count as failure). H3a and H3b are two signs of one idea (past behaviour, both from the customer's profile), not independent evidence.

| H | Hypothesis | Expected | Bin | Bookings | Cancel rate | Bin verdict | Result |
|---|---|---|---|---|---|---|---|
| H1 | lead time 181-365 and >365 days | high-risk | 181-365 | 3,589 | 55.3% | high-risk | **supported** |
| H1 | lead time 181-365 and >365 days | high-risk | >365 | 536 | 65.5% | high-risk | **supported** |
| H2 | 1 and 2+ special requests | low-risk | 1 | 5,666 | 22.2% | low-risk | **supported** |
| H2 | 1 and 2+ special requests | low-risk | 2+ | 2,639 | 21.3% | low-risk | **supported** |
| H3a | 1 and 2+ previous cancellations | high-risk | 1 | 1,007 | 95.0% | high-risk | **too small to judge** |
| H3a | 1 and 2+ previous cancellations | high-risk | 2+ | 81 | 54.3% | too small to judge | **too small to judge** |
| H3b | 1 and 2+ previous bookings not cancelled | low-risk | 1 | 260 | 5.4% | too small to judge | **too small to judge** |
| H3b | 1 and 2+ previous bookings not cancelled | low-risk | 2+ | 332 | 6.9% | too small to judge | **too small to judge** |

**Theory verdict: not falsified (neither H1 nor H2 fails, and at least one is supported).**

In the main run, both long lead-time bins have higher cancellation rates than overall and both bins with 1 or 2+ special requests have lower rates, which is the pattern the theory expects; this describes the data and does not show that uncertainty or commitment make guests cancel or stay. The verdict depends on keeping duplicates: without them H1 is too small to judge (the >365 bin falls below 400 bookings) and H2 is not supported (1 and 2+ special requests are no longer flagged), so the verdict becomes inconclusive. H3a and H3b cannot be judged because the 2+ previous cancellations bin (81 bookings) and both previous-bookings bins (260 and 332) are under 400 bookings, even though 1 previous cancellation alone is high-risk at 95.0%.

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | top_customer_type | top_customer_type_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 17,516 | 28.3% | 57 | Online TA | 54.0% | TA/TO | 80.2% | Transient | 73.4% | 7.6% |
| Non Refund | Non Refund | 2,430 | 99.4% | 186 | Groups | 62.8% | TA/TO | 93.7% | Transient | 88.0% | 72.7% |
| Refundable | Other | 27 | 22.2% | 169 | Groups | 96.3% | Direct | 66.7% | Transient-Party | 92.6% | 7.4% |

The raw gap (99.4% of Non Refund bookings cancelled vs 28.3% of No Deposit bookings) is not evidence that asking for a deposit makes guests cancel. The two groups are booked differently (`deposit_composition.csv`): Non Refund bookings are mostly in the Groups market segment (62.8%, vs Online TA 54.0% for No Deposit), are made much further ahead (median 186 days vs 57), and 72.7% of their rows are exact duplicates (vs 7.6%). The customer-type column points the other way (88.0% Transient for Non Refund), so the "group booking" reading is a possible reading, not checked. The adjusted check points the same way (+66.2 pp [+64.8, +67.6]), so the recorded characteristics analysed here do not explain the gap away; but with 2,415 of 2,430 Non Refund bookings cancelled, the size of that estimate is fragile [Uncertain: C3]. Characteristics not analysed here (the agent and company columns) or not recorded at all, and the way cancellations are recorded, may explain it. A near-total cancellation rate on non-refundable bookings is unusual, and I am not sure whether these rows are real guest cancellations or, for example, blocks of rooms released by an agent. Refundable (27 bookings) is too small to judge. A fair test would assign deposit terms at random among comparable bookings (same market segment, channel and lead-time bin) and compare cancellations and realised revenue, rather than comparing the existing deposit groups.

## Robustness: main run and without duplicate rows, side by side

Of the 19,973 rows analysed, 3,094 (15.5%) are exact copies of an earlier row in the file. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them). A copy means the same value in every non-personal column of the file, including columns excluded from the analysis, which take part in this check only: without a booking ID, matching the whole row avoids merging different bookings that only look alike on the analysed columns. Sensitivity check: on the analysed columns alone, 3,623 rows would count as copies.

|  | Main run (all rows) | Without duplicates |
|---|---|---|
| Rows analysed | 19,973 | 16,879 |
| Overall cancellation rate | 36.9% | 30.3% |
| Segments high-risk / low-risk / not flagged / too small | 6 / 10 / 41 / 10 | 5 / 8 / 43 / 11 |
| H1 result | supported | too small to judge |
| H2 result | supported | not supported |
| H3a result | too small to judge | too small to judge |
| H3b result | too small to judge | too small to judge |
| Theory verdict | not falsified (neither H1 nor H2 fails, and at least one is supported) | inconclusive (H1 and H2 cannot both be judged) |

7 of the 68 segments that appear in either run change verdict without duplicates (68, not 67, because meal = FB is a segment only in the main run and meal = Other only without duplicates):

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| lead_time_bin = >365 | high-risk | too small to judge | 65.5% | 54.0% |
| meal = FB | too small to judge | absent (pooled into Other) | 66.9% | n/a |
| meal = Other | absent (not a segment) | too small to judge | n/a | 48.7% |
| party_size_bin = 4+ | not flagged | high-risk | 41.5% | 41.2% |
| special_requests_bin = 0 | high-risk | not flagged | 47.6% | 37.5% |
| special_requests_bin = 1 | low-risk | not flagged | 22.2% | 22.7% |
| special_requests_bin = 2+ | low-risk | not flagged | 21.3% | 21.1% |

**Depend on keeping duplicates:** the high-risk flags for 0 special requests (ranked first by revenue at risk) and lead time >365 days; the low-risk flags for 1 and 2+ special requests; H1 and H2 being supported; and the theory verdict (not falsified with duplicates, inconclusive without). Party size 4+ goes the other way: it is high-risk only without duplicates (41.2%), and it had no adjusted check. The meal = FB / Other change is only a pooling difference between two too-small segments. I am not sure whether the duplicate rows are separate rooms or repeated records, so I cannot say which column is right.

**Hold either way (with and without duplicates) and in the adjusted check:** high-risk lead time 181-365 days, Non Refund deposit (adjusted estimate fragile, [Uncertain: C3]) and 1 previous cancellation; low-risk lead time 0-7 days, market segment Direct, channel Direct, adr 0-50 and customer type Transient-Party.

**Same verdict with and without duplicates, but the adjusted check does not hold**, so they are not listed as holding: market segment Groups (high-risk), and market segment Corporate, channel Corporate and repeated guests (low-risk).

The summary and actions rely mainly on flags that hold either way, with these exceptions: 0 special requests (summary item 1 and action 3) depends on keeping duplicates, and the theory verdict in the summary depends on keeping them.

## What this report does not show

These are links between booking characteristics and cancellations, not causes. The main alternative explanation for the top flags is who books them: the high-risk segments overlap heavily (for example 99.9% of Non Refund bookings have 0 special requests and 62.8% are in the Groups market segment, `flag_overlap.csv`), and most come through TA/TO, so several flags may describe one kind of booking, possibly made by intermediaries, rather than separate risks; that reading is possible, not checked. The agent and company columns, which would show who made each booking, were not analysed. The report also cannot say whether `length_of_stay` is the booked or the actual stay; I am not sure, so it was left out as possible leakage.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 67 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

1. **Reconfirmation for bookings made 181-365 days ahead** (55.3% cancelled; holds with and without duplicates and in the adjusted check, +8.5 pp). Randomly split new bookings in this lead-time bin: half get a reconfirmation contact at a fixed point before arrival that you choose, asking them to confirm or release the room; the other half get nothing (control). Measure the cancellation rate, how far before arrival cancellations happen (earlier releases are easier to resell) and realised room revenue in each half.
2. **Bookings from guests with exactly 1 previous cancellation** (95.0% cancelled; holds with and without duplicates and in the adjusted check, +59.2 pp; the 2+ bin is a separate segment, too small to judge). 59.0% of them are already Non Refund (`flag_overlap.csv`), so a deposit is not the obvious lever. Randomly assign half to be counted in your overbooking allowance (or to a reconfirmation contact) and keep the other half as now; measure cancellations, walked guests and realised revenue in each half.
3. **Bookings with 0 special requests** (47.6% cancelled; **depends on keeping duplicates**: not flagged without them). Randomly send half of new bookings with no special request a pre-arrival message inviting them to add requests or preferences; the other half get the standard confirmation. Measure the cancellation rate and realised revenue in each half. Run this only after checking what the duplicate rows are.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | The summary presented the customer mix as the explanation of the deposit gap, although the adjusted check still holds, and it left out the customer-type column (88.0% Transient) and the 72.7% duplicate share. | Summary, deposit trap bullet | Accepted and fixed: the bullet now lists how the groups differ, including the customer type and duplicate share, says the gap remains after adjusting and calls it unexplained, not a deposit effect. | Do not read the deposit gap as either a deposit effect or a customer-mix effect; it is unexplained. |
| C2 | "adr above 5000 per night" had no currency label. | Data used, row filters table | Accepted and fixed: the reason cell now reads "in the file's currency (assumed EUR)"; no number changed. | None beyond the label: no row was dropped by this rule. |
| C3 | The Non Refund adjusted check (+66.2 pp) comes from a segment where nearly every booking cancelled (2,415 of 2,430), a near-separated logit, so the estimate and its narrow CI may be unreliable; the report said "holds" without a caveat. | Summary item 3, high-risk text, deposit trap, robustness | Still uncertain: I changed the wording in the summary, the high-risk text, the deposit trap and the robustness list to say the direction is the same but the size is fragile, but the table cell still shows the tool's "+66.2 pp [+64.8, +67.6]; holds: yes", and I cannot check from the run's files whether a method that handles separation gives the same answer. | Treat Non Refund as "much higher rate, size of the adjusted gap not reliable"; do not quote +66.2 pp as a precise figure. |
| C4 | "Unrecorded ones (the agent or company...)": agent and company are recorded in the file, just not analysed. | Deposit trap text | Accepted and fixed: now "characteristics not analysed here (the agent and company columns) or not recorded at all". | Agent and company could be analysed later, after checking they are known at booking time. |
| C5 | "7 of 68 segment verdicts" sat next to "67 segments tested" without saying why the counts differ. | Robustness | Accepted and fixed: the sentence now says 68 segments appear in either run, and why (meal = FB in the main run only, meal = Other without duplicates only). | None: the counts are consistent. |
| C6 | Verdict cells showed "nan" for segments missing from one run. | Robustness, changed-verdicts table | Accepted and fixed: "nan" replaced by "absent (pooled into Other)" and "absent (not a segment)"; no number changed. | None. |

## Checks passed

- `validation.json`: passed, no errors; one warning: no currency stated, so money is labelled "in the file's currency (assumed EUR)". Before cleaning, 26 rows had 0 guests and 1 had a negative adr; both were dropped (see Row filters).
- `source_check.json`: the source file is unchanged (SHA-256 c96f3b5f6ce4... at the start and the end of the run).
- `report_check.json`: passed after the critic review (no untraceable numbers, no causal phrases, no structure or critic-table problems).

## Assumptions

See `assumptions.md` in this folder.
