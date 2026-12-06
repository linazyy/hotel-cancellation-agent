# Cancellation report: `data/derived/variants/V2_no_deposit.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 9 points: 7 accepted and fixed, 1 rejected, 1 still uncertain.

- **C4:** every "depends on duplicates" label uses whole-row duplicates (including excluded columns); whether verdicts change with duplicates defined on the analysed columns was not checked. Before acting on the robustness labels, confirm with whoever exports the file whether identical rows are separate rooms of one group booking.
- **Not sure:** whether the 3,094 duplicate rows are separate rooms or repeated records. This decides the 0-special-requests and lead time >365 flags and the theory verdict. Check how the export handles group bookings.
- **Not sure:** why guests with 1 previous cancellation cancel at 95.0%, with 56.2% of those rows duplicates. Check a sample of these bookings (agent, group, arrival date) in the booking system before running action 3.
- **Not sure:** whether no-shows are coded as cancelled (`is_canceled = 1`). Check the export's definition; if they are coded 0, all rates are understated.
- **Not sure:** whether amounts are in EUR. Confirm the currency of `adr`; the money figures and adr bins assume a EUR scale.

## Summary for the manager

- **Overall:** 36.9% of the 19,973 bookings analysed were cancelled (95% CI 36.3% to 37.6%), with 2,787,121 in the file's currency (assumed EUR) of booked revenue on cancelled bookings. Without duplicate rows the rate is 30.3%.
- **Top 3 high-risk segments by revenue at risk** (money at stake, not riskiness): (1) bookings with 0 special requests, 47.6% cancelled, 1,914,062 in the file's currency (assumed EUR), **this flag depends on keeping duplicate rows** (not flagged without them); (2) lead time 181-365 days, 55.3% cancelled, 747,661 in the file's currency (assumed EUR), flagged with and without duplicates (without them: 44.2% on 2,486 bookings vs 30.3% overall, +13.9 pp); (3) market segment Groups, 60.2% cancelled, 448,730 in the file's currency (assumed EUR), flagged with and without duplicates, but without them only just above the 10 pp rule (40.8% on 1,613 bookings vs 30.3% overall, +10.5 pp; `segments_dedup.csv`). [Uncertain: C4] The highest rate is in bookings by guests with 1 previous cancellation (95.0%, 1,007 bookings), also flagged with and without duplicates. Lead time >365 days is flagged only when duplicates are kept. All 15 adjusted checks converged, and all 5 high-risk flags hold in them.
- **Theory verdict: not falsified** on all rows (long lead times high-risk, 1 and 2+ special requests low-risk), but it **depends on keeping duplicates**: without them the verdict is inconclusive (H1 too small to judge, H2 not supported). I am not sure whether the duplicate rows are separate rooms or repeated records, and this decides which picture is right. [Uncertain: C4]
- **Deposit:** this file has no deposit or prepayment column, so the deposit comparison could not be done and nothing here says anything about deposits.
- **First action to test:** a reconfirmation step for Groups-segment bookings, on a random half of them with the other half as control, measuring the cancellation rate and realised revenue (see Actions to test). It targets a flag that holds with and without duplicates and in the adjusted check.

## Data used

Rows analysed: **19,973** after the filters below. Characteristics found: hotel, lead_time, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: deposit_type.

| Standard field | Your column |
|---|---|
| is_canceled | `is_canceled` (cancelled = [1]) |
| hotel | `hotel` |
| lead_time | `lead_time` |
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
| load | 20,000 | 20,000 | 0 | read 31 non-personal columns from V2_no_deposit.csv |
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

Decision rule: a segment is **high-risk** if its rate is at least 10 pp above the overall rate and its 95% CI lies above it; **low-risk** is the mirror image; segments with fewer than 400 bookings are **too small to judge**. 64 segments tested: 5 high-risk, 10 low-risk, 40 not flagged, 9 too small to judge.

## High-risk segments, ranked by revenue at risk

| Rank | Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|---|
| 1 | special_requests_bin = 0 | 11,668 | 47.6% | 46.7% to 48.5% | +10.7 pp | 1,914,062 | 23.5% | +22.8 pp [+21.5, +24.0]; holds: yes | not flagged |
| 2 | lead_time_bin = 181-365 | 3,589 | 55.3% | 53.7% to 57.0% | +18.4 pp | 747,661 | 30.7% | +12.4 pp [+10.7, +14.1]; holds: yes | high-risk |
| 3 | market_segment = Groups | 3,295 | 60.2% | 58.5% to 61.8% | +23.2 pp | 448,730 | 51.0% | +18.1 pp [+16.2, +20.1]; holds: yes | high-risk |
| 4 | previous_cancellations_bin = 1 | 1,007 | 95.0% | 93.5% to 96.2% | +58.1 pp | 225,355 | 56.2% | +60.2 pp [+58.6, +61.8]; holds: yes | high-risk |
| 5 | lead_time_bin = >365 | 536 | 65.5% | 61.4% to 69.4% | +28.5 pp | 58,558 | 55.8% | +18.4 pp [+14.8, +21.9]; holds: yes | too small to judge |

The rank is by revenue at risk: the money at stake, which grows with a segment's size. It is **not** a ranking of how risky a segment is; for that, compare the "vs overall" column.

Adjusted check (logit; HC1 robust errors; average marginal effect of the segment indicator (statsmodels)): 15 of 15 fits converged. It holds every other characteristic equal; it is associational, not causal. To let the model converge, these control levels were merged into their characteristic's most common level, in the model only: customer_type=Other (n 91, 13.2% cancelled) into Transient; distribution_channel=Other (n 31, 19.4% cancelled) into TA/TO; market_segment=Other (n 35, 22.9% cancelled) into Online TA; previous_cancellations_bin=2+ (n 81, 54.3% cancelled) into 0.

**Who books the high-risk segments** (`flag_composition.csv`; the segment's own characteristic is left blank):

| Segment | Bookings | Top market segment | Top distribution channel | Top customer type | Median lead time (days) |
|---|---|---|---|---|---|
| special_requests_bin = 0 | 11,668 | Online TA 29.3% | TA/TO 78.1% | Transient 70.3% | 78 |
| lead_time_bin = 181-365 | 3,589 | Online TA 35.0% | TA/TO 91.6% | Transient 61.1% | 247 |
| market_segment = Groups | 3,295 |  | TA/TO 86.6% | Transient-Party 54.3% | 165 |
| previous_cancellations_bin = 1 | 1,007 | Groups 53.2% | TA/TO 86.9% | Transient 51.8% | 258 |
| lead_time_bin = >365 | 536 | Groups 66.2% | TA/TO 95.9% | Transient 57.1% | 423 |

**Overlap between high-risk segments** (`flag_overlap.csv`; pairs where at least 25% of A is also in B):

| Segment A | Bookings in A | Segment B | Share of A in B |
|---|---|---|---|
| market_segment = Groups | 3,295 | special_requests_bin = 0 | 91.4% |
| previous_cancellations_bin = 1 | 1,007 | special_requests_bin = 0 | 88.1% |
| lead_time_bin = >365 | 536 | special_requests_bin = 0 | 78.5% |
| lead_time_bin = >365 | 536 | market_segment = Groups | 66.2% |
| lead_time_bin = 181-365 | 3,589 | special_requests_bin = 0 | 66.0% |
| previous_cancellations_bin = 1 | 1,007 | lead_time_bin = 181-365 | 58.0% |
| previous_cancellations_bin = 1 | 1,007 | market_segment = Groups | 53.2% |
| market_segment = Groups | 3,295 | lead_time_bin = 181-365 | 35.3% |
| lead_time_bin = 181-365 | 3,589 | market_segment = Groups | 32.4% |
| special_requests_bin = 0 | 11,668 | market_segment = Groups | 25.8% |

The high-risk segments overlap heavily. The booking channel does not set them apart: TA/TO is the top channel in every one (78.1% to 95.9%, `flag_composition.csv`), but it is also the channel of 16,339 of all 19,973 bookings (`segments.csv`), and the low-risk segments with 1 and 2+ special requests (87.2%, 86.7%) and Transient-Party (81.6%) are just as TA/TO-heavy (`critic_recompute.json`). Groups is a large part of the >365 lead-time and previous-cancellation flags: 66.2% of lead time >365 bookings and 53.2% of bookings with 1 previous cancellation are in the Groups market segment, and 91.4% of Groups bookings have 0 special requests (`flag_overlap.csv`). For the two largest flags it is a smaller part: only 32.4% of lead time 181-365 bookings are Groups, and the top market segment of both the 0-requests and the 181-365 flags is Online TA (29.3% and 35.0%, `flag_composition.csv`), which points away from a group-booking reading. The customer-type column points partly the other way too: the top customer type in every flagged segment except Groups is Transient (51.8% to 70.3%), and within Groups only 54.3% are Transient-Party (`flag_composition.csv`); customer type Transient-Party is itself a low-risk segment (25.0% cancelled). So "these are group bookings" explains part of the pattern, not all of it. All five high-risk flags hold in the adjusted check (each "holds: yes"; 15 of 15 fits converged). Why 1 previous cancellation goes with a 95.0% rate, and why 56.2% of those rows are duplicates, I am not sure; a possible reading, not checked, is that these are repeated group allotments from the same agents.

![Flagged segments](fig_segments.png)

## Low-risk segments

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| lead_time_bin = 0-7 | 3,257 | 9.4% | 8.5% to 10.5% | -27.5 pp | 65,196 | 2.4% | -25.1 pp [-26.5, -23.6]; holds: yes | low-risk |
| is_repeated_guest = Yes | 634 | 14.5% | 12.0% to 17.5% | -22.4 pp | 16,945 | 6.2% | -9.3 pp [-18.1, -0.5]; holds: yes | low-risk |
| market_segment = Direct | 2,153 | 15.5% | 14.0% to 17.1% | -21.4 pp | 154,659 | 1.1% | -16.1 pp [-19.7, -12.5]; holds: yes | low-risk |
| distribution_channel = Direct | 2,496 | 17.3% | 15.9% to 18.8% | -19.6 pp | 174,555 | 4.1% | -8.3 pp [-12.3, -4.3]; holds: yes | low-risk |
| market_segment = Corporate | 880 | 20.0% | 17.5% to 22.8% | -16.9 pp | 34,145 | 9.5% | -0.9 pp [-6.5, +4.7]; holds: no (CI includes 0) | low-risk |
| adr_bin = 0-50 | 1,999 | 20.8% | 19.0% to 22.6% | -16.2 pp | 59,066 | 7.0% | -6.5 pp [-8.9, -4.2]; holds: yes | low-risk |
| special_requests_bin = 2+ | 2,639 | 21.3% | 19.8% to 22.9% | -15.6 pp | 266,480 | 2.0% | -14.2 pp [-15.7, -12.6]; holds: yes | not flagged |
| special_requests_bin = 1 | 5,666 | 22.2% | 21.2% to 23.3% | -14.7 pp | 606,580 | 5.3% | -14.6 pp [-15.9, -13.4]; holds: yes | not flagged |
| distribution_channel = Corporate | 1,107 | 22.7% | 20.3% to 25.2% | -14.3 pp | 45,741 | 12.1% | -3.8 pp [-8.8, +1.1]; holds: no (CI includes 0) | low-risk |
| customer_type = Transient-Party | 4,198 | 25.0% | 23.7% to 26.3% | -12.0 pp | 248,732 | 28.8% | -24.9 pp [-26.2, -23.7]; holds: yes | low-risk |

Flags whose adjusted check converged but does **not** hold once the other characteristics are held equal: distribution_channel = Corporate (-3.8 pp [-8.8, +1.1]; holds: no (CI includes 0)); market_segment = Corporate (-0.9 pp [-6.5, +4.7]; holds: no (CI includes 0)).

## Too small to judge

meal = FB (n = 124), meal = Undefined (n = 182), previous_cancellations_bin = 2+ (n = 81), customer_type = Other (n = 91), previous_bookings_not_canceled_bin = 1 (n = 260), previous_bookings_not_canceled_bin = 2+ (n = 332), distribution_channel = Other (n = 31), market_segment = Other (n = 35), market_segment = Complementary (n = 130)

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

On all rows the pattern fits the theory: long lead times (55.3% and 65.5% cancelled) are associated with higher rates, and bookings with 1 or 2+ special requests (22.2% and 21.3%) with lower rates than overall. This is not robust to the duplicate rows: without them the >365 bin has too few bookings to judge, and the 1 and 2+ special-request bins stay below the overall rate but not by the 10 pp the rule requires, so H2 is not supported and the verdict becomes inconclusive. H3a and H3b cannot be judged because the 2+ previous-cancellation bin and both previous-bookings bins have fewer than 400 bookings, even though the 1 previous-cancellation bin on its own is high-risk.

## Robustness: main run and without duplicate rows, side by side

Of the 19,973 rows analysed, 3,094 (15.5%) are exact copies of an earlier row in the file. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them). A copy means the same value in every non-personal column of the file, including columns excluded from the analysis, which take part in this check only: without a booking ID, matching the whole row avoids merging different bookings that only look alike on the analysed columns. Sensitivity check: on the analysed columns alone, 3,623 rows would count as copies.

|  | Main run (all rows) | Without duplicates |
|---|---|---|
| Rows analysed | 19,973 | 16,879 |
| Overall cancellation rate | 36.9% | 30.3% |
| Segments high-risk / low-risk / not flagged / too small | 5 / 10 / 40 / 9 | 4 / 8 / 42 / 10 |
| H1 result | supported | too small to judge |
| H2 result | supported | not supported |
| H3a result | too small to judge | too small to judge |
| H3b result | too small to judge | too small to judge |
| Theory verdict | not falsified (neither H1 nor H2 fails, and at least one is supported) | inconclusive (H1 and H2 cannot both be judged) |

7 of 65 segment verdicts change without duplicates (the meal = FB and meal = Other rows are not real changes, see below the table):

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| lead_time_bin = >365 | high-risk | too small to judge | 65.5% | 54.0% |
| meal = FB | too small to judge | not a separate level (pooled into Other) | 66.9% | n/a |
| meal = Other | not a separate level | too small to judge | n/a | 48.7% |
| party_size_bin = 4+ | not flagged | high-risk | 41.5% | 41.2% |
| special_requests_bin = 0 | high-risk | not flagged | 47.6% | 37.5% |
| special_requests_bin = 1 | low-risk | not flagged | 22.2% | 22.7% |
| special_requests_bin = 2+ | low-risk | not flagged | 21.3% | 21.1% |

The meal = FB and meal = Other rows only reflect pooling: without duplicates, FB has fewer than 100 bookings and is pooled into "Other" (76 bookings, `dedup_comparison.csv`); both are too small to judge either way.

**Depend on keeping duplicates** [Uncertain: C4]**:** the high-risk flag on 0 special requests (ranked first by revenue at risk), the high-risk flag on lead time >365 days, the low-risk flags on 1 and 2+ special requests, the H1 and H2 results and the theory verdict. Party size 4+ is high-risk only **without** duplicates (41.2% vs 30.3% overall), and is not flagged on all rows.

**Hold either way (with and without duplicates, and in the adjusted check):** high-risk lead time 181-365 days, market segment Groups and 1 previous cancellation; low-risk lead time 0-7 days, repeated guests, market segment Direct, distribution channel Direct, adr 0-50 and customer type Transient-Party. Market segment Corporate and distribution channel Corporate are low-risk with and without duplicates, but their adjusted checks do not hold (CI includes 0), so they are **not** counted as holding.

The summary is mostly built on flags that hold either way, with these exceptions: the first-ranked segment (0 special requests), the lead time >365 flag and the theory verdict depend on keeping duplicates, as labelled there. The actions target only flags that hold either way. Duplicates are concentrated in the high-risk segments (51.0% of Groups rows, 56.2% of rows with 1 previous cancellation, 55.8% of lead time >365 rows), so the rates of these segments are the most sensitive to how the duplicates are read.

## What this report does not show

These are links between booking characteristics and cancellation, not causes. These data do not show that a long lead time or zero special requests makes a guest cancel; these segments also differ from the rest in who books them. The main alternative explanation for the >365 lead-time, Groups and 1-previous-cancellation flags is group business: they overlap with the Groups market segment (66.2% and 53.2% of the first and last are Groups, `flag_overlap.csv`), so they may reflect how group organisers hold and release rooms rather than anything about individual guests (a possible reading, not checked). The booking channel is not a good alternative explanation: TA/TO is the channel of 16,339 of all 19,973 bookings (`segments.csv`) and is as common in low-risk segments as in high-risk ones (`critic_recompute.json`). For the 0-requests and 181-365 flags, whose top market segment is Online TA, I have no checked explanation of who books them. The adjusted check holds the other recorded characteristics equal, but not unrecorded ones such as the agent (left unmapped) or contract terms with tour operators. The file has no deposit column, so prepayment conditions, which may differ between these sources, are an unrecorded difference here.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 64 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section). The duplicate test matches whole rows, including excluded columns; whether any "depends on duplicates" verdict would change if duplicates were defined on the analysed columns alone (3,623 rows) was not checked [Uncertain: C4].
- **No-shows.** The outcome is `is_canceled = 1`. I assume no-shows are coded 1 (counted as cancelled), but I am not sure: this was not verified, and the excluded `reservation_status` column has a "No-Show" level. If no-shows are coded 0, the overall rate and every segment rate understate cancellations plus no-shows.
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

Each action targets a flag that holds with and without duplicates and in the adjusted check; none depends on keeping duplicates. They are tests, not policies: the flags show where cancellations concentrate, not what would reduce them.

1. **Market segment Groups (60.2% cancelled, 3,295 bookings; without duplicates 40.8% on 1,613 bookings, +10.5 pp, only just above the 10 pp rule, because 51.0% of these rows are duplicates).** Who: new Groups-segment bookings, randomly split in two. Treatment half: a reconfirmation date before arrival (date set by you), after which unconfirmed rooms are released for resale. Control half: current terms. Measure: cancellation rate, rooms released and resold, and realised revenue per booked room in each half.
2. **Lead time 181-365 days (55.3% cancelled, 3,589 bookings; without duplicates 44.2% on 2,486 bookings, +13.9 pp).** Who: bookings made 181-365 days before arrival, randomly split. Treatment: a reconfirmation message part-way to arrival, with an easy cancel-now option so that rooms come back early. Control: no message. Measure: cancellation rate, how early cancellations arrive, and share of cancelled rooms resold.
3. **Guests with exactly 1 previous cancellation (95.0% cancelled, 1,007 bookings).** Who: new bookings from guests with exactly 1 previous cancellation (not 2+, which is too small to judge), randomly split. Treatment: a reconfirmation request before arrival. Control: standard process. Measure: cancellation rate and realised revenue. Because 56.2% of these rows are duplicates and only 441 remain without them, start small.

Not recommended as a target yet: 0 special requests, the largest segment by revenue at risk, because its flag depends on keeping duplicates.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | Groups and lead time 181-365 were described only by their all-row rates, although many of their rows are duplicates; without duplicates Groups only just clears the 10 pp rule. | Summary; Actions 1-2 | Accepted and fixed: the summary and actions 1-2 now give the without-duplicates rate, bookings and gap (Groups 40.8% on 1,613, +10.5 pp; 181-365 44.2% on 2,486, +13.9 pp, from `segments_dedup.csv`) and say Groups is only just above the rule. | The Groups flag is weaker than 60.2% suggests; treat the Groups test as checking a moderate gap. |
| C2 | The "travel agents / tour operators" explanation does not set the flagged segments apart: TA/TO is 81.8% of all bookings and as common in low-risk segments. | Who books the high-risk segments; What this report does not show | Accepted and fixed: both paragraphs now state the base (TA/TO is the channel of 16,339 of all 19,973 bookings, `segments.csv`) and the low-risk shares (87.2%, 86.7%, 81.6%, `critic_recompute.json`) and drop the channel as an explanation; only the Groups overlap is kept. | Do not read the flags as a travel-agent problem; the channel mix is similar across high- and low-risk segments. |
| C3 | "Groups is a large part of the long-lead flags" covers only >365; for 181-365 only 32.4% are Groups, and Online TA is the top market segment of the two largest flags. | Who books the high-risk segments | Accepted and fixed: the sentence now says "the >365 lead-time" flag and adds the 32.4% and the Online TA shares (29.3%, 35.0%). | The two largest flags (0 requests, 181-365) are not mainly group bookings; their explanation is open. |
| C4 | The duplicate test uses every non-personal column, including excluded ones; the report does not say whether verdicts change if duplicates are defined on the analysed columns (3,623 rows). | Robustness; Limits | Still uncertain: the pipeline runs the robustness check only with whole-row duplicates, so I cannot tell from the run's files whether any verdict changes under the narrower definition. The Limits now say this was not checked. | The "depends on duplicates" labels rest on one definition of a duplicate; ask whoever exports the file whether identical rows are separate rooms. |
| C5 | The without-duplicates theory verdict reason "H1 and H2 cannot both be judged" is wrong, since H2 was judged (not supported). | Robustness table | Rejected: the reason is the tool's own text from `overall_dedup.json` and is literally true: H1 is too small to judge, so H1 and H2 cannot both be judged, and the verdict "inconclusive" is what the rule gives. The summary and the Theory section already state the detail (H1 too small to judge, H2 not supported). | No change in meaning: without duplicates the theory is inconclusive, with H2 not supported. |
| C6 | "7 of 65 verdicts change" counts meal = FB and meal = Other, which are pooling artefacts, and the table showed "nan". | Robustness | Accepted and fixed: the "nan" cells now read "not a separate level", the sentence above the table flags the two meal rows, and a note below explains the pooling (Other: 76 bookings). | The real changes are the five non-meal rows; meal is too small to judge either way. |
| C7 | "A long lead time or zero special requests does not make a guest cancel" is a causal claim of no effect. | What this report does not show | Accepted and fixed: reworded to "These data do not show that a long lead time or zero special requests makes a guest cancel". | The report makes no causal claim in either direction. |
| C8 | The report never says whether no-shows are counted as cancelled. | Limits | Accepted and fixed: a "No-shows" limit is added (assumed coded 1, not verified) and a matching line is in "Read this first". | If no-shows are coded 0, all rates understate cancellations plus no-shows. |
| C9 | The Checks section pointed to a `report_check.json` result that did not exist yet. | Checks passed | Accepted and fixed: the line now says `report_check.py` runs last and writes `report_check.json`, and any failure is listed in "Read this first". | See `report_check.json` for the final check. |

## Checks passed

- `validation.json`: passed, no errors; one warning: no currency stated, so money is labelled "in the file's currency (assumed EUR)". I am not sure the amounts are in EUR; the adr bins and the 5000 cut-off assume roughly EUR-scale prices.
- `source_check.json`: the source file is unchanged (same SHA-256 at the start and end of the run).
- `report_check.json`: `report_check.py` runs last, after this report is written, and writes its result to `report_check.json` in this folder. If it fails, the failures are listed in "Read this first".

## Assumptions

See `assumptions.md` in this folder.
