# Cancellation report: `data/derived/variants/smoke.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

<!-- ANALYST (after the critic): one line with how many points the critic raised and how many were accepted and fixed, rejected, and still uncertain; then one line per still-uncertain point, starting with its ID (e.g. C3), saying what to check before acting. If report_check still fails after two corrections, say so here and list what failed. -->

## Summary for the manager

<!-- ANALYST: 5 plain-English bullets: overall rate, the top 3 high-risk segments by revenue at risk, the theory verdict, the deposit trap in one line, the first action to test. Use only numbers that appear in the tables below. -->

## Data used

Rows analysed: **499** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: none.

**Not analysable in this file** (not counted among the segments tested):

- `arrival_month`: every level had fewer than 100 bookings, so all were pooled into one level ('Other') that is the whole file.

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
| load | 500 | 500 | 0 | read 32 non-personal columns from smoke.csv |
| outcome_missing | 500 | 500 | 0 | outcome is missing |
| party_missing | 500 | 500 | 0 | missing value in adults, children, babies |
| party_zero | 500 | 499 | 1 | booking has 0 guests (adults + children + babies = 0) |
| adr_invalid | 499 | 499 | 0 | adr is missing or negative |
| adr_extreme | 499 | 499 | 0 | adr above 5000 per night (data error) |
| lead_time_invalid | 499 | 499 | 0 | lead time missing or negative |

## Other columns in your data

- `arrival_date_year`: not analysed; could be added to the contract after checking it is known at booking time.
- `arrival_date_week_number`: not analysed; could be added to the contract after checking it is known at booking time.
- `arrival_date_day_of_month`: not analysed; could be added to the contract after checking it is known at booking time.
- `reserved_room_type`: not analysed; could be added to the contract after checking it is known at booking time.
- `agent`: not analysed; could be added to the contract after checking it is known at booking time.
- `company`: not analysed; could be added to the contract after checking it is known at booking time.

## Overall cancellation rate

**37.3%** of bookings were cancelled (186 of 499; 95% CI 33.1% to 41.6%). Booked revenue on cancelled bookings (adr x nights, before any rebooking): **67,891** in the file's currency (assumed EUR).

Decision rule: a segment is **high-risk** if its rate is at least 10 pp above the overall rate and its 95% CI lies above it; **low-risk** is the mirror image; segments with fewer than 400 bookings are **too small to judge**. 43 segments tested: 0 high-risk, 1 low-risk, 3 not flagged, 39 too small to judge.

## High-risk segments, ranked by revenue at risk

No segment is flagged high-risk.

The adjusted check holds every other characteristic equal (logistic regression, HC1 errors); it is associational, not causal.

<!-- ANALYST: 2-4 sentences on what the top segments have in common, in plain English. -->

![Flagged segments](fig_segments.png)

## Low-risk segments

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| deposit_type = No Deposit | 430 | 27.2% | 23.2% to 31.6% | -10.1 pp | 52,197 | 0.0% | not estimable (model did not converge) | not flagged |

## Too small to judge

distribution_channel = TA/TO (n = 399), customer_type = Transient (n = 373), meal = BB (n = 387), special_requests_bin = 0 (n = 296), party_size_bin = 2 (n = 335), market_segment = Online TA (n = 236), hotel = City Hotel (n = 323), hotel = Resort Hotel (n = 176), market_segment = Other (n = 263), lead_time_bin = 31-90 (n = 133), adr_bin = 101-150 (n = 147), nights_bin = 3-4 (n = 187), lead_time_bin = 91-180 (n = 109), nights_bin = 5-7 (n = 91), adr_bin = 51-100 (n = 234), lead_time_bin = 181-365 (n = 99), party_size_bin = 3 (n = 45), meal = Other (n = 112), deposit_type = Other (n = 69), nights_bin = 0-2 (n = 198), adr_bin = >200 (n = 19), nights_bin = >7 (n = 23), special_requests_bin = 2+ (n = 72), adr_bin = 151-200 (n = 47), special_requests_bin = 1 (n = 131), distribution_channel = Other (n = 100), previous_cancellations_bin = 1 (n = 30), party_size_bin = 1 (n = 100), customer_type = Transient-Party (n = 105), lead_time_bin = 8-30 (n = 66), customer_type = Other (n = 21), previous_bookings_not_canceled_bin = 1 (n = 3), party_size_bin = 4+ (n = 19), adr_bin = 0-50 (n = 52), lead_time_bin = >365 (n = 14), lead_time_bin = 0-7 (n = 78), is_repeated_guest = Yes (n = 17), previous_cancellations_bin = 2+ (n = 1), previous_bookings_not_canceled_bin = 2+ (n = 10)

## Theory and hypotheses

Theory, tested descriptively, not causally: bookings with more uncertainty about the stay are expected to cancel more often; bookings that show more commitment are expected to cancel less often. A hypothesis is supported only if every bin in its range gets the expected flag. The theory verdict uses H1 and H2 only: not supported if both fail; not falsified if neither fails and at least one is supported; otherwise inconclusive, including a mixed result (too small to judge does not count as failure). H3a and H3b are two signs of one idea (past behaviour, both from the customer's profile), not independent evidence.

| H | Hypothesis | Expected | Bin | Bookings | Cancel rate | Bin verdict | Result |
|---|---|---|---|---|---|---|---|
| H1 | lead time 181-365 and >365 days | high-risk | 181-365 | 99 | 58.6% | too small to judge | **too small to judge** |
| H1 | lead time 181-365 and >365 days | high-risk | >365 | 14 | 71.4% | too small to judge | **too small to judge** |
| H2 | 1 and 2+ special requests | low-risk | 1 | 131 | 20.6% | too small to judge | **too small to judge** |
| H2 | 1 and 2+ special requests | low-risk | 2+ | 72 | 19.4% | too small to judge | **too small to judge** |
| H3a | 1 and 2+ previous cancellations | high-risk | 1 | 30 | 93.3% | too small to judge | **too small to judge** |
| H3a | 1 and 2+ previous cancellations | high-risk | 2+ | 1 | 0.0% | too small to judge | **too small to judge** |
| H3b | 1 and 2+ previous bookings not cancelled | low-risk | 1 | 3 | 33.3% | too small to judge | **too small to judge** |
| H3b | 1 and 2+ previous bookings not cancelled | low-risk | 2+ | 10 | 0.0% | too small to judge | **too small to judge** |

**Theory verdict: inconclusive (H1 and H2 cannot both be judged).**

<!-- ANALYST: 2-3 sentences interpreting the verdicts without causal language. -->

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 430 | 27.2% | 66 | Online TA | 54.9% | TA/TO | 77.7% | 0.0% |
| Non Refund | Other | 68 | 100.0% | 201 | Other | 100.0% | TA/TO | 95.6% | 2.9% |
| Refundable | Other | 1 | 100.0% | 169 | Other | 100.0% | Other | 100.0% | 0.0% |

<!-- ANALYST: explain why the raw deposit gap is not evidence that deposits cause cancellations (who books each deposit type), and what a fair test would be. -->

## Robustness: main run and without duplicate rows, side by side

Of the 499 rows analysed, 2 (0.4%) are exact copies of an earlier row in the file. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them).

|  | Main run (all rows) | Without duplicates |
|---|---|---|
| Rows analysed | 499 | 497 |
| Overall cancellation rate | 37.3% | 37.0% |
| Segments high-risk / low-risk / not flagged / too small | 0 / 1 / 3 / 39 | 0 / 0 / 4 / 39 |
| H1 result | too small to judge | too small to judge |
| H2 result | too small to judge | too small to judge |
| H3a result | too small to judge | too small to judge |
| H3b result | too small to judge | too small to judge |
| Theory verdict | inconclusive (H1 and H2 cannot both be judged) | inconclusive (H1 and H2 cannot both be judged) |

1 of 43 segment verdicts change without duplicates:

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| deposit_type = No Deposit | low-risk | not flagged | 27.2% | 27.2% |

<!-- ANALYST: say which conclusions DEPEND on keeping duplicates (any flag, hypothesis or theory verdict that changes above) and which hold either way; the summary and actions must rely mainly on the ones that hold either way. -->

## What this report does not show

<!-- ANALYST: plain English: these are links, not causes; name the main alternative explanation for the top flags (who books them). -->

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 43 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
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
