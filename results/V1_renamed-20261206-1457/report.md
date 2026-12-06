# Cancellation report: `data/derived/variants/V1_renamed.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

- The critic raised 8 points: 6 accepted and fixed, 1 rejected, 1 still uncertain.
- C4: the "depends on keeping duplicates" labels (0 special requests, lead time >365, 1 and 2+ special requests, the theory verdict) rest on a duplicate definition that also matches excluded columns; before acting on them, check with the booking system whether identical rows are separate rooms of one group booking or repeated records.
- **Not sure:** whether no-shows are counted as cancelled in `booking_status` (it has only Canceled and Not_Canceled); check how the export codes no-shows, because if they are Not_Canceled every rate here is understated.
- **Not sure:** whether the 3,094 duplicate rows are separate rooms or repeated records; check a few with the booking system before relying on any flag that depends on keeping them.
- **Not sure:** whether the Non Refund bookings (99.4% cancelled) are real guest bookings whose deposit was kept or room blocks released by agents; check a sample with the travel agents before treating its revenue at risk as money lost or changing deposit terms.

## Summary for the manager

- **Overall:** 36.9% of the 19,973 bookings analysed were cancelled (7,379). Booked revenue on cancelled bookings: 2,787,121 in the file's currency (assumed EUR). Without duplicate rows the rate is 30.3% (16,879 rows).
- **Top 3 high-risk segments by revenue at risk** (the money at stake, which grows with size; not a ranking of how risky a segment is):
  - 0 special requests: 47.6% cancelled, 1,914,062 in the file's currency (assumed EUR). **Depends on keeping duplicates**: not flagged without them. [Uncertain: C4]
  - lead time 181-365 days: 55.3% cancelled, 747,661 in the file's currency (assumed EUR). High-risk with and without duplicates; the adjusted check holds.
  - deposit type Non Refund: 99.4% cancelled, 581,911 in the file's currency (assumed EUR). High-risk with and without duplicates; the adjusted check holds, but see the deposit trap below.
- **Theory verdict:** not falsified in the main run (long lead times high-risk, 1 and 2+ special requests low-risk). This **depends on keeping duplicates**: without them the verdict is inconclusive (H1 too small to judge, H2 not supported). [Uncertain: C4]
- **Deposit trap:** Non Refund bookings cancel at 99.4% against 28.3% for No Deposit, but they are a different group of bookings (62.8% Groups market segment, median lead time 186 days against 57, 72.7% duplicate rows); customer type is Transient for both (88.0% and 73.4%), so it does not separate them. This is not evidence that deposits cause cancellations.
- **First action to test:** a reconfirmation contact for bookings made 181-365 days ahead, against a randomly chosen control group that gets the usual messages (see Actions to test). Of the flags the actions rely on, lead time 181-365 days and 1 previous cancellation hold with and without duplicates; the third action (0 special requests) depends on keeping them. [Uncertain: C4]

## Data used

Rows analysed: **19,973** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: none.

| Standard field | Your column |
|---|---|
| is_canceled | `booking_status` (cancelled = ['Canceled']) |
| hotel | `hotel` |
| lead_time | `lead_time` |
| deposit_type | `deposit_type` |
| market_segment | `market_segment_type` |
| distribution_channel | `distribution_channel` |
| customer_type | `customer_type` |
| is_repeated_guest | `repeated_guest` |
| previous_cancellations | `no_of_previous_cancellations` |
| previous_bookings_not_canceled | `no_of_previous_bookings_not_canceled` |
| meal | `type_of_meal_plan` |
| special_requests | `no_of_special_requests` |
| arrival_month | `arrival_month` |
| adr | `avg_price_per_room` |
| weekend_nights | `no_of_weekend_nights` |
| week_nights | `no_of_week_nights` |
| adults | `no_of_adults` |
| children | `no_of_children` |
| babies | `no_of_babies` |

Columns **not used**:

| Column | Why | Reason |
|---|---|---|
| `country` | leakage | excluded as a precaution: a guest's nationality is often only confirmed at check-in, so it may be recorded differently for guests who never arrive |
| `assigned_room_type` | leakage | assigned at check-in, so only complete for guests who arrived |
| `required_car_parking_space` | leakage | excluded as a precaution: parking is often recorded or confirmed at arrival, so it may be filled in only for guests who arrive |
| `reservation_status` | leakage | records the outcome itself (Canceled / Check-Out / No-Show) |
| `reservation_status_date` | leakage | date of the final status, known only after the outcome |
| `booking_changes` | post-booking | can be updated after booking, up to the cancellation or arrival |
| `days_in_waiting_list` | post-booking | measured until confirmation, may be updated after booking |

Row filters (each printed by `clean.py`):

| Step | Before | After | Removed | Reason |
|---|---|---|---|---|
| load | 20,000 | 20,000 | 0 | read 32 non-personal columns from V1_renamed.csv |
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

The high-risk segments are largely the same bookings seen from different angles. Almost all Non Refund bookings (99.9%) and most Groups-segment bookings (91.4%) have 0 special requests; 62.8% of Non Refund bookings and 66.2% of bookings made more than 365 days ahead are in the Groups market segment; and 59.0% of bookings by guests with 1 previous cancellation are Non Refund (`flag_overlap.csv`). Their channel barely sets them apart: TA/TO is the top channel for 86.6% to 95.9% of the four smaller flags (`flag_composition.csv`), but 16,339 of all 19,973 bookings come through TA/TO anyway (`segments.csv`). The customer-type column points the other way for every flag except market_segment = Groups: the top customer type is Transient, not a group type, for 0 special requests (70.3%), lead time 181-365 (61.1%), Non Refund (88.0%), 1 previous cancellation (51.8%) and lead time >365 (57.1%); only Groups has Transient-Party on top (54.3%). **Market segment = Groups does not hold in the adjusted check** (-0.2 pp [-2.6, +2.2]; holds: no): once lead time, deposit type and the other characteristics are held equal, Groups bookings cancel at about the same rate as the rest. That its raw gap comes from its overlap with Non Refund (46.3%) and long lead times is a possible reading, not checked. All 16 adjusted fits converged.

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

In the main run the pattern matches the theory: bookings made far ahead have higher cancellation rates than average, and bookings with 1 or 2+ special requests have lower rates. "Not falsified" means the data did not contradict the theory, not that it proves it, and the verdict **depends on keeping duplicates**: without them H1 is too small to judge (the >365-day bin falls below 400 bookings) and H2 is not supported (both request bins are no longer flagged), so the verdict becomes inconclusive [Uncertain: C4]. For H3a, guests with 1 previous cancellation cancel at 95.0%, but the 2+ bin has only 81 bookings, so the hypothesis cannot be judged.

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | top_customer_type | top_customer_type_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 17,516 | 28.3% | 57 | Online TA | 54.0% | TA/TO | 80.2% | Transient | 73.4% | 7.6% |
| Non Refund | Non Refund | 2,430 | 99.4% | 186 | Groups | 62.8% | TA/TO | 93.7% | Transient | 88.0% | 72.7% |
| Refundable | Other | 27 | 22.2% | 169 | Groups | 96.3% | Direct | 66.7% | Transient-Party | 92.6% | 7.4% |

Non Refund bookings cancel at 99.4% and No Deposit bookings at 28.3%, but the two groups are booked by different customers (`deposit_composition.csv`). The top market segment for Non Refund is Groups (62.8%), against Online TA (54.0%) for No Deposit; Non Refund bookings are made further ahead (median 186 days against 57) and come more often through TA/TO (93.7% against 80.2%). The customer-type column is Transient for both (88.0% and 73.4%), so customer type does not separate them. 72.7% of Non Refund rows are exact copies of another row, against 7.6% for No Deposit, which fits blocks of identical rooms booked together [Uncertain: C4]. A cancellation rate this close to 100% on non-refundable terms is unusual; **I am not sure** whether these rows are real guest bookings that were cancelled (with the deposit kept) or blocks of rooms released by agents, and the file cannot tell. If the deposit was kept, the revenue at risk shown for this segment overstates the money lost. The adjusted check (+66.2 pp, holds) holds the recorded characteristics equal, not unrecorded ones such as how agents hold room blocks. So the gap is not evidence that deposits cause cancellations. A fair test would offer deposit terms at random to comparable bookings (same market segment, channel and lead-time bin) and compare cancellation rates and net revenue kept.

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
| Theory verdict | not falsified (neither H1 nor H2 fails, and at least one is supported) | inconclusive (H1 too small to judge, H2 not supported: a mixed result) |

7 of 68 segment verdicts change without duplicates:

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| lead_time_bin = >365 | high-risk | too small to judge | 65.5% | 54.0% |
| meal = FB | too small to judge | not a separate level (pooled into Other) | 66.9% | n/a |
| meal = Other | not a separate level | too small to judge | n/a | 48.7% |
| party_size_bin = 4+ | not flagged | high-risk | 41.5% | 41.2% |
| special_requests_bin = 0 | high-risk | not flagged | 47.6% | 37.5% |
| special_requests_bin = 1 | low-risk | not flagged | 22.2% | 22.7% |
| special_requests_bin = 2+ | low-risk | not flagged | 21.3% | 21.1% |

**Depend on keeping duplicates:** the flags on 0 special requests (high-risk), 1 and 2+ special requests (low-risk) and lead time >365 days (high-risk); the H1 and H2 results and the theory verdict. [Uncertain: C4] Party size 4+ is flagged high-risk only without duplicates (41.2%, 694 bookings in `segments_dedup.csv`). (The meal = FB / Other rows only reflect FB being pooled into "Other" when there are fewer rows.)

**Hold either way, and the adjusted check also holds:** high-risk lead time 181-365 days, Non Refund deposit and 1 previous cancellation; low-risk lead time 0-7 days, Direct market segment, Direct distribution channel, adr 0-50 and Transient-Party customers.

**Hold either way on duplicates, but the adjusted check does not hold**, so they are not listed above: high-risk Groups market segment; low-risk repeated guests, Corporate market segment and Corporate distribution channel.

The summary and actions rely mainly on flags that hold either way; the exceptions are the 0-special-requests segment (top of the revenue ranking and the third action) and the theory verdict, which depend on keeping duplicates. **I am not sure** whether the duplicate rows are separate rooms or repeated records; the main run treats them as separate rooms.

## What this report does not show

These are links between booking characteristics and cancellations, not causes. The main alternative explanation for the top flags is who books them: the long-lead, Non Refund, Groups and 1-previous-cancellation segments overlap heavily (62.8% of Non Refund bookings are in the Groups market segment, 59.0% of 1-previous-cancellation bookings are Non Refund, `flag_overlap.csv`), so a flag on one of them may describe the same set of bookings rather than separate risks. Whether those are room blocks held by travel agents is a possible reading, not checked: the top customer type for most of them is Transient (`flag_composition.csv`), and the `agent` and `company` columns were not analysed. The adjusted check holds the recorded characteristics equal, not unrecorded ones. **I am not sure** whether no-shows are counted as cancelled in this file: `booking_status` has only the values Canceled and Not_Canceled, and the column that separates no-shows (`reservation_status`) is excluded as leakage; if no-shows are coded Not_Canceled, every rate here is understated.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 67 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

1. **Lead time 181-365 days** (high-risk with and without duplicates; adjusted check holds). Who gets it: a random half of new bookings made 181-365 days before arrival get a reconfirmation message at a fixed point before arrival, with an easy way to cancel or change. Who does not: the other half get the usual messages. Measure: cancellation rate, how far before arrival cancellations happen (earlier ones can be resold), and net revenue per booking. Run it separately for the >365-day bin only if the manager accepts that this bin depends on keeping duplicates.
2. **Exactly 1 previous cancellation** (high-risk with and without duplicates; adjusted check holds; guests with 2+ previous cancellations are a separate bin, too small to judge, and are not included). Who gets it: a random half of new bookings from guests with 1 previous cancellation get a personal confirmation call or message shortly after booking. Who does not: the other half. Measure: cancellation rate and net revenue per booking. Because 59.0% of this segment is Non Refund and 53.2% Groups (`flag_overlap.csv`), randomise within deposit type and report results for each.
3. **0 special requests** (high-risk **only when duplicates are kept**; not flagged without them) [Uncertain: C4]. Who gets it: a random half of bookings with no special request get a pre-arrival message inviting them to state preferences. Who does not: the other half. Measure: cancellation rate and net revenue per booking. This tests whether the association can be acted on; it does not assume that asking for requests changes cancellations.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | The summary's deposit line left out customer type, which points the other way (Transient for both deposit types). | Summary, deposit trap bullet | Accepted and fixed: the bullet now says customer type is Transient for both (88.0% and 73.4%), so it does not separate them. | The deposit gap is explained by market segment, lead time and duplicate share, not by customer type. |
| C2 | The TA/TO share was offered as "who books" the flags without the base share: most bookings come through TA/TO anyway. | High-risk text; What this report does not show | Accepted and fixed: both passages were rewritten; the base count (16,339 of 19,973 bookings through TA/TO) is cited and the "same bookings" reading now rests on the overlaps (Groups, Non Refund, lead time). | The channel does not set the risky segments apart; their overlap with each other does. |
| C3 | Customer type points the other way for 5 of 6 high-risk flags, not 2; >365 was omitted. | High-risk text | Accepted and fixed: the sentence now lists all five flags with Transient on top (including >365 at 57.1%) and names Groups as the only exception. | The "group block" reading is weaker than the market-segment shares alone suggest. |
| C4 | Duplicates are matched on every non-personal column, including excluded ones (e.g. a post-outcome date, agent, company); every "depends on duplicates" label rests on that definition, and on the analysed columns alone 3,623 rows would count as copies. | Robustness section and every "depends on duplicates" label | Still uncertain: the definition and both counts are disclosed, but the run has no version of the duplicate-free analysis that uses the 3,623-row definition, so I cannot say whether any label would change. | Treat the labels marked [Uncertain: C4] as provisional; ask whether identical rows are separate rooms before acting on them. |
| C5 | The duplicate-free theory verdict's reason "(H1 and H2 cannot both be judged)" was misleading: H2 was judged (not supported). | Robustness table | Accepted and fixed: the cell now reads "inconclusive (H1 too small to judge, H2 not supported: a mixed result)". | Without duplicates the theory is neither confirmed nor rejected. |
| C6 | "7 of 68 verdicts change" uses 68 levels while 67 segments are tested, and 2 of the 7 rows are only the meal FB / Other pooling. | Robustness section | Rejected: 68 is the number of rows in `dedup_comparison.csv` (levels from both runs, including meal = Other, which exists only without duplicates), and the text below the table already says the meal FB / Other rows only reflect pooling. | No change in meaning: the real verdict changes are the ones listed under "Depend on keeping duplicates". |
| C7 | "nan" appeared as a verdict in the changed-verdicts table. | Robustness table | Accepted and fixed: replaced by "not a separate level (pooled into Other)". | Easier to read; no number changed. |
| C8 | A phrase in the Checks passed line about report_check tripped the causal-phrase check. | Checks passed | Accepted and fixed: reworded to "a failure would be listed in 'Read this first'". | None. |

## Checks passed

- `validation.json`: passed, no errors; one warning: no currency in `mapping.json`, so money is labelled "in the file's currency (assumed EUR)".
- `source_check.json`: the source file is unchanged (SHA-256 `72e0ccb6760d...` at the start and end of the run).
- `report_check.json`: passed after the critic review (no untraceable numbers, no causal phrases, no structure or critic problems), after one correction.

## Assumptions

See `assumptions.md` in this folder.
