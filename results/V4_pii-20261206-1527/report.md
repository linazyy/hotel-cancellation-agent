# Cancellation report: `data/derived/variants/V4_pii.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 10 points: 9 accepted and fixed, 0 rejected, 1 still uncertain.

C5: the adjusted check merges guests with 2+ previous cancellations into the "0 previous cancellations" level; before relying on the adjusted-check figures (+8.5 pp for lead time 181-365, +66.2 pp for Non Refund, -0.2 pp for Groups), ask an analyst to rerun the check with 2+ merged into 1 and compare.

**Not sure:** whether no-shows are coded as cancelled (`is_canceled = 1`) in this file; check in the booking system how a no-show is recorded before comparing this rate with other reports.

**Not sure:** whether Non Refund rows (99.4% cancelled, 72.7% duplicates) are ordinary guest bookings or blocks of rooms recorded under one deposit code; check this in the booking system before acting on the Non Refund or 1-previous-cancellation flags (actions 2 and 3).

## Summary for the manager

- **Overall:** 36.9% of the 19,973 bookings analysed were cancelled (95% CI 36.3% to 37.6%), with 2,787,121 in the file's currency (assumed EUR) of booked revenue on cancelled bookings. Without duplicate rows the rate is 30.3%.
- **Top 3 high-risk segments by revenue at risk** (the money at stake, which grows with size; not a ranking of how risky they are):
  1. bookings with **0 special requests**: 47.6% cancelled, 1,914,062 in the file's currency (assumed EUR) at risk. This flag **depends on keeping duplicates**: without them it is not flagged.
  2. **lead time 181-365 days**: 55.3% cancelled, 747,661 in the file's currency (assumed EUR) at risk. Holds with and without duplicates, and in the adjusted check (+8.5 pp) [Uncertain: C5].
  3. **Non Refund deposit**: 99.4% cancelled, 581,911 in the file's currency (assumed EUR) at risk. Holds with and without duplicates and in the adjusted check (+66.2 pp) [Uncertain: C5], but 72.7% of its rows are duplicates.
- **Theory** (more uncertainty about the stay goes with more cancellations, more commitment with fewer): **not falsified** on all rows, but **inconclusive** without duplicates, so this verdict depends on keeping them.
- **Deposit trap:** Non Refund bookings cancel far more often than No Deposit ones (99.4% vs 28.3%). They are booked partly by different customers (62.8% Groups market segment and a median lead time of 186 days, against 54.0% Online TA and 57 days), but both types are mostly Transient customers (88.0% and 73.4%) and mostly TA/TO (93.7% and 80.2%). Holding the recorded characteristics equal narrows the gap only from +71.1 pp to +66.2 pp, so the recorded differences in who books explain little of it; the rest may come from how these rows are recorded (72.7% are duplicates). This is not evidence that a deposit policy changes cancellations.
- **First action to test:** a reconfirmation contact for bookings with lead time 181-365 days, randomised against a control group that gets the usual process (see Actions to test).

## Data used

Rows analysed: **19,973** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: nights as a single column; it is derived as weekend + week nights and analysed as nights_bin.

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
| `guest_name` | personal data | dropped before any value was read |
| `guest_email` | personal data | dropped before any value was read |

Row filters (each printed by `clean.py`):

| Step | Before | After | Removed | Reason |
|---|---|---|---|---|
| load | 20,000 | 20,000 | 0 | read 32 non-personal columns from V4_pii.csv |
| outcome_missing | 20,000 | 20,000 | 0 | outcome is missing |
| party_missing | 20,000 | 20,000 | 0 | missing value in adults, children, babies |
| party_zero | 20,000 | 19,974 | 26 | booking has 0 guests (adults + children + babies = 0) |
| adr_invalid | 19,974 | 19,973 | 1 | adr is missing or negative |
| adr_extreme | 19,973 | 19,973 | 0 | adr above 5000 per night (data error) |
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

Adjusted check (logit; HC1 robust errors; average marginal effect of the segment indicator (statsmodels)): 16 of 16 fits converged. It holds every other characteristic equal; it is associational, not causal. To let the model converge, these control levels were merged into their characteristic's most common level, in the model only: customer_type=Other (n 91, 13.2% cancelled) into Transient; deposit_type=Other (n 27, 22.2% cancelled) into No Deposit; distribution_channel=Other (n 31, 19.4% cancelled) into TA/TO; market_segment=Other (n 35, 22.9% cancelled) into Online TA; previous_cancellations_bin=2+ (n 81, 54.3% cancelled) into 0. This last merge puts guests with 2+ previous cancellations into the same reference level as guests with none, which blurs the previous-cancellation control in every fit except the one for 1 previous cancellation; I cannot say from the run's files how much it moves the other estimates. [Uncertain: C5]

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

The high-risk segments overlap heavily, so they are not six separate problems. Most of them sit inside "0 special requests" (99.9% of Non Refund bookings, 91.4% of Groups bookings and 88.1% of bookings with 1 previous cancellation), and the Groups market segment runs through several: 62.8% of Non Refund bookings, 53.2% of bookings with 1 previous cancellation and 66.2% of bookings with lead time >365 days are Groups (`flag_overlap.csv`). They come mostly through the TA/TO channel (78.1% to 95.9% across the six segments, `flag_composition.csv`). Customer type points the other way: the top customer type is Transient in five of the six segments (for example 88.0% of Non Refund bookings), and only Groups itself is mostly Transient-Party (54.3%), so "group bookings" by market segment are not the same as group contracts by customer type. **market_segment = Groups does not hold in the adjusted check** (-0.2 pp [-2.6, +2.2]; holds: no): once lead time, deposit type and the other characteristics are held equal, Groups bookings cancel at about the same rate as the rest, so its raw gap of +23.2 pp is associated with those other characteristics rather than with the segment itself [Uncertain: C5]. The other five high-risk flags hold in the adjusted check; 16 of 16 fits converged. A possible reading, not checked: tour operators reserve blocks of rooms far ahead and release the unsold ones, which would show up as long lead times, no special requests and Non Refund rows.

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

On all rows, both parts of the theory fit the data: long lead times (181-365 and >365 days) have higher cancellation rates than average, and bookings with 1 or 2+ special requests have lower rates. This is a pattern of association, not proof that uncertainty or commitment is what separates the groups. The verdict is fragile: without duplicate rows, the >365 bin falls below 400 bookings (H1 becomes too small to judge) and the special-request bins are no longer flagged (H2 becomes not supported), so the theory verdict becomes inconclusive. H3a and H3b cannot be judged because their 2+ or both bins have fewer than 400 bookings, although 1 previous cancellation alone is high-risk at 95.0%.

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | top_customer_type | top_customer_type_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 17,516 | 28.3% | 57 | Online TA | 54.0% | TA/TO | 80.2% | Transient | 73.4% | 7.6% |
| Non Refund | Non Refund | 2,430 | 99.4% | 186 | Groups | 62.8% | TA/TO | 93.7% | Transient | 88.0% | 72.7% |
| Refundable | Other | 27 | 22.2% | 169 | Groups | 96.3% | Direct | 66.7% | Transient-Party | 92.6% | 7.4% |

Non Refund bookings cancel at 99.4% against 28.3% for No Deposit, which looks as if asking for a non-refundable deposit goes with cancelling. It is not evidence of that. The two deposit types are booked partly by different customers (`deposit_composition.csv`): Non Refund bookings are mostly Groups market segment (62.8%) and made far ahead (median lead time 186 days), while No Deposit bookings are mostly Online TA (54.0%) with a median lead time of 57 days. Other columns point the other way: both are mostly Transient customers (88.0% and 73.4%) and mostly TA/TO (93.7% and 80.2%). These recorded differences explain little of the gap: the adjusted check, which holds market segment, channel, customer type, lead time and the other recorded characteristics equal, narrows it only from +71.1 pp (raw, against all other bookings) to +66.2 pp (`adjusted.csv`). Most of the gap is therefore not explained by anything recorded in this file. It cannot be read as an effect of the deposit either: the check cannot hold equal who made the booking (the `agent` and `company` columns were not analysed) or how the booking system records group blocks. 72.7% of Non Refund rows are exact duplicates of another row, against 7.6% for No Deposit. A cancellation rate this close to 100% for bookings that are meant to be non-refundable is unusual, and I am not sure these rows are ordinary guest bookings rather than blocks of rooms recorded under one deposit code. Refundable (27 bookings) is too small to judge. A fair test would assign the deposit condition at random among comparable bookings (for example the same channel and lead-time band), with a control group on the current condition, and compare cancellation rate and realised revenue.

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

7 of 68 segment verdicts change without duplicates (67 segments in each run; the table has 68 rows because meal = FB is a segment only on all rows and is pooled into meal = Other without duplicates):

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| lead_time_bin = >365 | high-risk | too small to judge | 65.5% | 54.0% |
| meal = FB | too small to judge | not a segment in this run | 66.9% | n/a |
| meal = Other | not a segment in this run | too small to judge | n/a | 48.7% |
| party_size_bin = 4+ | not flagged | high-risk | 41.5% | 41.2% |
| special_requests_bin = 0 | high-risk | not flagged | 47.6% | 37.5% |
| special_requests_bin = 1 | low-risk | not flagged | 22.2% | 22.7% |
| special_requests_bin = 2+ | low-risk | not flagged | 21.3% | 21.1% |

**Depend on keeping duplicates:** the high-risk flags for 0 special requests (the largest by revenue at risk) and lead time >365 days; the low-risk flags for 1 and 2+ special requests; H1, H2 and the theory verdict. Party size 4+ is high-risk only without duplicates. (The meal = FB / Other rows only reflect FB being pooled into "Other" in the smaller file.)

**Hold either way** (same flag with and without duplicates, and the converged adjusted check holds [Uncertain: C5]): high-risk lead time 181-365 days, Non Refund deposit and 1 previous cancellation; low-risk lead time 0-7 days, market segment Direct, distribution channel Direct, adr 0-50 and customer type Transient-Party.

**Same flag either way, but the adjusted check does not hold**, so these are not listed as holding: high-risk market segment Groups; low-risk is_repeated_guest = Yes, market segment Corporate and distribution channel Corporate.

The summary and the actions rely mainly on flags that hold either way, with one exception in the summary: the top-ranked segment, 0 special requests, depends on keeping duplicates, and so does the theory verdict.

## What this report does not show

These are links between booking characteristics and cancellation, not causes. A flagged segment may cancel more because of who books it, not because of the characteristic itself: the high-risk segments share the same bookers, mostly TA/TO channel and, for several of them, the Groups market segment (see the overlap table). The main alternative explanation for the top flags is that they mark block bookings by tour operators and agents, which are booked early, carry no special requests and may be released in bulk; this is a possible reading, not checked, because the `agent` and `company` columns were not analysed. The report also cannot say whether a duplicate row is a separate room or a repeated record, and several conclusions change with that answer.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 67 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

1. **Reconfirmation for lead time 181-365 days** (high-risk with and without duplicates; adjusted check +8.5 pp, holds [Uncertain: C5]). Randomly split new bookings with lead time 181-365 days into two groups: one gets a reconfirmation contact ahead of arrival with an easy way to release the room early, the control group gets the usual process. Measure the cancellation rate, how early cancellations arrive (an early release can be resold), and realised revenue per booking in the file's currency (assumed EUR).
2. **Guests with exactly 1 previous cancellation: check the records first, then test** (95.0% cancelled; high-risk with and without duplicates; adjusted check +59.2 pp, holds [Uncertain: C5]). This segment shares the record doubt raised for Non Refund: 56.2% of its rows are duplicates, 59.0% are Non Refund and 53.2% are Groups (`segments.csv`, `flag_overlap.csv`), and without duplicates it shrinks from 1,007 to 441 bookings (`hypotheses_dedup.csv`). So first check in the booking system whether these rows are individual guest bookings or repeated block records. If they are individual bookings, randomly assign half of new bookings from guests with exactly 1 previous cancellation to a reconfirmation request and the other half to the usual process; measure cancellation rate and realised revenue. Bookings with 2+ previous cancellations are a separate segment, too small to judge, and are not targeted. Since 59.0% of this segment is already Non Refund, a stricter deposit alone is unlikely to be a useful test here.
3. **Non Refund bookings: check the records first, then test.** Before acting on the 99.4% rate, check in the booking system whether Non Refund rows (72.7% of them duplicates) are individual guest bookings or room blocks held by tour operators. The test below applies only if that check confirms they are blocks; the block reading is not checked in this report. The test population is then new Non Refund block bookings (the flagged segment deposit_type = Non Refund): randomly assign comparable Non Refund blocks (same channel and lead-time band) to an earlier release date or to the current terms, and measure the share of rooms released, the cancellation rate and the realised revenue. If the rows turn out to be individual guest bookings, I have no tested action for this segment yet. Do not use the deposit gap to change the deposit policy for other customers.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | "Read this first" must carry one "Not sure" line for each of the two "I am not sure" points in the body. | Read this first | Accepted and fixed: the box now has a "Not sure" line for the no-show coding and one for whether Non Refund rows are ordinary guest bookings. | The two open data questions are in the box at the top. |
| C2 | The deposit gap was explained by "different customers", but the adjusted check holding those characteristics equal still leaves +66.2 pp, so the cited shares do not account for the gap. | Summary (deposit trap); The deposit trap | Accepted and fixed: both passages now say the recorded differences narrow the gap only from +71.1 pp to +66.2 pp, so most of it is not explained by the recorded columns, and that it is still not evidence of a deposit effect. | Do not read the Non Refund gap as explained by customer mix, nor as an effect of the deposit; check how these rows are recorded first. |
| C3 | The summary line on deposits left out the columns that point the other way (Transient, TA/TO). | Summary (deposit trap) | Accepted and fixed: the summary line now says both types are mostly Transient (88.0% and 73.4%) and mostly TA/TO (93.7% and 80.2%). | The two deposit groups are less different than the market-segment share alone suggests. |
| C4 | "Missing from this file: nights" reads as if stay length was not analysed. | Data used | Accepted and fixed: the line now says nights has no single column and is derived from weekend + week nights and analysed as nights_bin. | Stay length is covered. |
| C5 | In the adjusted model, 2+ previous cancellations (54.3% cancelled) is merged into 0, not into the nearer level 1, which blurs the previous-cancellation control. | High-risk segments (adjusted check note) | Still uncertain: the merge is made by the tool and I did not rerun the model with a different merge, so the estimates are unchanged; I added the limitation next to the note. It touches every adjusted check except the one for 1 previous cancellation, and the group concerned has only 81 bookings, but I cannot say from the run's files how much it moves the estimates. | Treat the adjusted-check figures as approximate; the flags marked [Uncertain: C5] rely on them. |
| C6 | "Almost all ... TA/TO (78.1% to 95.9%)" overstates it for the largest segment. | High-risk segments (text under the overlap table) | Accepted and fixed: now reads "They come mostly through the TA/TO channel (78.1% to 95.9% ...)". | The channel is the most common one, not nearly the only one. |
| C7 | "7 of 68 segment verdicts" conflicts with "67 segments tested". | Robustness | Accepted and fixed: the line now explains that each run has 67 segments and the table has 68 rows because meal = FB is pooled into meal = Other without duplicates. | No segment is missing; the counts agree. |
| C8 | The changed-verdicts table showed "nan" as a verdict. | Robustness table | Accepted and fixed: "nan" replaced by "not a segment in this run" (no number changed). | Readable table. |
| C9 | Action 2 (1 previous cancellation) skips the record check that the report asks for on Non Refund, though the segment overlaps heavily with it. | Actions to test, action 2 | Accepted and fixed: action 2 now starts with the same record check and states that 56.2% of its rows are duplicates, 59.0% Non Refund, 53.2% Groups, and that it shrinks from 1,007 to 441 bookings without duplicates. | Check the records before running the test on this segment. |
| C10 | Action 3 targeted "new blocks", not the flagged Non Refund segment, and relied on an unchecked reading. | Actions to test, action 3 | Accepted and fixed: action 3 now applies only if the record check confirms Non Refund rows are blocks, and its population is new Non Refund block bookings; it also says there is no tested action yet if they are individual bookings. | Action 3 is conditional on the record check. |

## Checks passed

- `validation.json`: passed, no errors; one warning: no currency stated, so money is labelled "in the file's currency (assumed EUR)".
- `source_check.json`: the source file is unchanged (same SHA-256 before and after the run).
- `report_check.json`: `report_check.py` passed after the critic review (no untraceable numbers, no causal phrases, no structure or critic-table problems).

## Assumptions

See `assumptions.md` in this folder. One of them is open: I am not sure no-shows are coded as cancelled (`is_canceled = 1`) in this file, because the column that would show it (`reservation_status`) is excluded as leakage.
