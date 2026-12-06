# Cancellation report: `data/raw/hotels.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

<!-- ANALYST (after the critic): one line with how many points the critic raised and how many were accepted and fixed, rejected, and still uncertain; then one line per still-uncertain point, starting with its ID (e.g. C3), saying what to check before acting. If report_check still fails after two corrections, say so here and list what failed. -->

## Summary for the manager

<!-- ANALYST: 5 plain-English bullets: overall rate, the top 3 high-risk segments by revenue at risk, the theory verdict, the deposit trap in one line, the first action to test. Use only numbers that appear in the tables below. -->

## Data used

Rows analysed: **119,204** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: none.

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
| 1 | special_requests_bin = 0 | 70,199 | 47.8% | 47.4% to 48.1% | +10.7 pp | 11,517,948 | 37.6% | not estimable (model did not converge) | not flagged |
| 2 | lead_time_bin = 181-365 | 21,533 | 55.5% | 54.8% to 56.1% | +18.4 pp | 4,419,447 | 48.0% | not estimable (model did not converge) | high-risk |
| 3 | deposit_type = Non Refund | 14,586 | 99.4% | 99.2% to 99.5% | +62.3 pp | 3,598,937 | 92.9% | not estimable (model did not converge) | high-risk |
| 4 | market_segment = Groups | 19,790 | 61.1% | 60.4% to 61.8% | +24.0 pp | 2,800,544 | 75.1% | not estimable (model did not converge) | not flagged |
| 5 | previous_cancellations_bin = 1 | 6,048 | 94.4% | 93.8% to 95.0% | +57.4 pp | 1,289,955 | 76.8% | not estimable (model did not converge) | high-risk |
| 6 | lead_time_bin = >365 | 3,147 | 67.7% | 66.0% to 69.3% | +30.6 pp | 355,836 | 82.1% | not estimable (model did not converge) | high-risk |
| 7 | meal = FB | 798 | 59.9% | 56.5% to 63.2% | +22.8 pp | 177,990 | 54.9% | not estimable (model did not converge) | too small to judge |
| 8 | previous_cancellations_bin = 2+ | 431 | 52.9% | 48.2% to 57.6% | +15.8 pp | 52,089 | 36.0% | not estimable (model did not converge) | too small to judge |

The adjusted check holds every other characteristic equal (logistic regression, HC1 errors); it is associational, not causal.

<!-- ANALYST: 2-4 sentences on what the top segments have in common, in plain English. -->

![Flagged segments](fig_segments.png)

## Low-risk segments

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| previous_bookings_not_canceled_bin = 1 | 1,538 | 5.1% | 4.1% to 6.4% | -31.9 pp | 19,788 | 3.9% | not estimable (model did not converge) | low-risk |
| previous_bookings_not_canceled_bin = 2+ | 2,074 | 5.8% | 4.9% to 6.9% | -31.2 pp | 18,165 | 0.7% | not estimable (model did not converge) | low-risk |
| lead_time_bin = 0-7 | 19,632 | 9.6% | 9.2% to 10.0% | -27.5 pp | 449,353 | 7.3% | not estimable (model did not converge) | low-risk |
| customer_type = Group | 574 | 10.1% | 7.9% to 12.8% | -27.0 pp | 17,325 | 5.7% | not estimable (model did not converge) | low-risk |
| market_segment = Complementary | 728 | 12.2% | 10.0% to 14.8% | -24.8 pp | 270 | 4.9% | not estimable (model did not converge) | low-risk |
| is_repeated_guest = Yes | 3,754 | 14.7% | 13.6% to 15.8% | -22.4 pp | 100,298 | 10.4% | not estimable (model did not converge) | low-risk |
| market_segment = Direct | 12,581 | 15.4% | 14.7% to 16.0% | -21.7 pp | 993,386 | 6.4% | not estimable (model did not converge) | low-risk |
| distribution_channel = Direct | 14,610 | 17.5% | 16.9% to 18.1% | -19.6 pp | 1,140,859 | 11.3% | -6.1 pp [-8.0, -4.2]; holds: yes | low-risk |
| market_segment = Corporate | 5,282 | 18.8% | 17.7% to 19.8% | -18.3 pp | 196,383 | 20.5% | not estimable (model did not converge) | low-risk |
| special_requests_bin = 2+ | 15,825 | 21.2% | 20.5% to 21.8% | -15.9 pp | 1,668,567 | 8.6% | not estimable (model did not converge) | not flagged |
| adr_bin = 0-50 | 11,830 | 21.3% | 20.5% to 22.0% | -15.8 pp | 354,308 | 18.0% | not estimable (model did not converge) | low-risk |
| special_requests_bin = 1 | 33,180 | 22.0% | 21.6% to 22.5% | -15.0 pp | 3,534,715 | 12.7% | not estimable (model did not converge) | not flagged |
| distribution_channel = Corporate | 6,651 | 22.1% | 21.1% to 23.1% | -15.0 pp | 286,209 | 23.9% | +1.2 pp [-0.8, +3.2]; holds: no (CI includes 0) | low-risk |
| meal = Undefined | 1,169 | 24.5% | 22.1% to 27.0% | -12.6 pp | 110,076 | 57.9% | not estimable (model did not converge) | low-risk |
| customer_type = Transient-Party | 25,083 | 25.4% | 24.9% to 26.0% | -11.6 pp | 1,488,677 | 53.4% | not estimable (model did not converge) | low-risk |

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

<!-- ANALYST: 2-3 sentences interpreting the verdicts without causal language. -->

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 104,456 | 28.4% | 57 | Online TA | 53.9% | TA/TO | 80.5% | 17.6% |
| Non Refund | Non Refund | 14,586 | 99.4% | 183 | Groups | 62.9% | TA/TO | 93.6% | 92.9% |
| Refundable | Refundable | 162 | 22.2% | 169 | Groups | 80.2% | Direct | 60.5% | 34.0% |

<!-- ANALYST: explain why the raw deposit gap is not evidence that deposits cause cancellations (who books each deposit type), and what a fair test would be. -->

## Robustness: main run and without duplicate rows, side by side

Of the 119,204 rows analysed, 31,980 (26.8%) are exact copies of an earlier row in the file. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them).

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

<!-- ANALYST: say which conclusions DEPEND on keeping duplicates (any flag, hypothesis or theory verdict that changes above) and which hold either way; the summary and actions must rely mainly on the ones that hold either way. -->

## What this report does not show

<!-- ANALYST: plain English: these are links, not causes; name the main alternative explanation for the top flags (who books them). -->

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 68 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

<!-- ANALYST: 2-3 actions, each tied to a flagged segment and framed as a test with a control group (e.g. an A/B test), with what to measure. -->

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

<!-- ANALYST: one table row per issue in the Issues table of critic_review.md: | ID | The critic's point | Where | Response | What it means for you |. Response starts with exactly one of: 'Accepted and fixed' (what changed; only if the flagged content itself changed, since a note next to unchanged content is 'Still uncertain'), 'Rejected' (the reason), 'Still uncertain' (why). Every still-uncertain ID also goes in 'Read this first' and as [Uncertain: Cn] next to the finding it affects. If there are no issues, write 'The critic raised no issues.' -->

## Checks passed

<!-- ANALYST: validation.json, source_check.json, report_check.json results. -->

## Assumptions

See `assumptions.md` in this folder.
