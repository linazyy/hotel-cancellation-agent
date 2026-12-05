# Cancellation report: `data/derived/variants/smoke.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 6 points: 6 accepted and fixed, 0 rejected, 0 still uncertain.

report_check: passed (see `report_check.json`).

## Summary for the manager

- **Overall rate:** 37.3% of bookings were cancelled (186 of 499; 95% CI 33.1% to 41.6%). This holds with and without the duplicate rows (37.0% without them).
- **No high-risk segment.** No segment is flagged high-risk, with or without duplicates. The file is small: 39 of the 44 segments have fewer than 400 bookings and are too small to judge, so there is no top-3 list by revenue at risk. This is a lack of evidence, not evidence that no risky group exists.
- **Theory verdict: inconclusive** (H1 and H2 cannot both be judged), with and without duplicates.
- **Deposit trap:** the only flag, `deposit_type = No Deposit` as low-risk (27.2% vs 37.3% overall), depends on keeping 2 duplicate rows, and the bookings with a deposit are a different group of customers (booked much earlier, almost all through travel agents / tour operators), so the gap says nothing about what a deposit does.
- **First action:** before any test, re-run this analysis on a larger export (a prerequisite, not a test). The first test is then to check, and test at random, the deposit terms for travel-agent bookings with long lead times, with a control group that keeps the current terms.

## Data used

Rows analysed: **499** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: none.

**Arrival month could not be analysed in this file.** Every month has fewer than 100 bookings, so all twelve were pooled into one "Other" level that is the whole file (`arrival_month = Other`, 499 bookings, 0.0 pp vs overall). Seasonality was therefore not checked, and one of the 44 "segments" counted below is the whole file.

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

Decision rule: a segment is **high-risk** if its rate is at least 10 pp above the overall rate and its 95% CI lies above it; **low-risk** is the mirror image; segments with fewer than 400 bookings are **too small to judge**. 44 segments tested: 0 high-risk, 1 low-risk, 39 too small to judge.

## High-risk segments, ranked by revenue at risk

No segment is flagged high-risk.

The adjusted check holds every other characteristic equal (logistic regression, HC1 errors); it is associational, not causal.

With only 499 bookings, almost every segment falls under the 400-booking minimum, so the rule cannot flag them either way. Every too-small segment whose rate is at least 10 pp above the overall rate, largest gap first: the pooled deposit types Non Refund / Refundable (100.0%, +62.7 pp, 69 bookings), 1 previous cancellation (93.3%, +56.1 pp, 30 bookings), lead time >365 days (71.4%, +34.2 pp, 14 bookings), lead time 181-365 days (58.6%, +21.3 pp, 99 bookings), no special requests (49.0%, +11.7 pp, 296 bookings) and adr >200 (47.4%, +10.1 pp, 19 bookings). These are leads for a larger export, not findings; the smallest of them rest on a handful of bookings.

![Flagged segments](fig_segments.png)

## Low-risk segments

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| deposit_type = No Deposit | 430 | 27.2% | 23.2% to 31.6% | -10.1 pp | 52,197 | 0.0% | -67.1 pp [+nan, +nan]; holds: no (CI includes 0) | not flagged |

How to read this row: the flag only just passes the rule (-10.1 pp against a 10 pp threshold) and disappears without the duplicate rows. **The adjusted-check cell is not usable:** the model did not converge (`converged = False` in `adjusted.csv`) and there is no confidence interval, so the label "CI includes 0" printed by the tool is not the real reason it does not hold; the -67.1 pp estimate should be ignored. I am not sure why the model failed; one possible reason is that every booking in the other deposit group was cancelled (69 of 69), which a logistic regression cannot fit well. "No Deposit" is low-risk here mainly because the overall rate it is compared with (37.3%) includes 69 deposit bookings that all cancelled.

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

Every bin is below the 400-booking minimum, so no hypothesis can be supported or rejected from this file. The raw rates point the way the theory expects (long lead times cancel more often than the overall 37.3%, bookings with special requests less often), but with these sample sizes that pattern could be chance; I am not sure it would hold in a larger export. The H3a bin with 2+ previous cancellations has a single booking, so its 0.0% rate means nothing.

## The deposit trap

| deposit_type | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|
| No Deposit | 430 | 27.2% | 66 | Online TA | 54.9% | TA/TO | 77.7% | 0.0% |
| Other | 69 | 100.0% | 192 | Other | 100.0% | TA/TO | 94.2% | 2.9% |

"Other" pools the two deposit types with fewer than 100 bookings each (Non Refund and Refundable). Read at face value, the table says that bookings with a deposit cancelled every time and bookings without one cancelled 27.2% of the time. That is a real link in this file, but it is not evidence that asking for a deposit makes a booking more likely to be cancelled, or that dropping deposits would help, because the two groups are different customers:

- deposit bookings were made much earlier (median lead time 192 days vs 66), and in this file longer lead times also have higher raw cancellation rates (58.6% for 181-365 days, though too small to judge);
- none of them came through Online TA (the top market segment for deposit bookings is the pooled "Other" group at 100.0%), and 94.2% came through travel agents / tour operators, against 77.7% for no-deposit bookings;
- all the duplicate rows in the file sit in this group (2.9% of it vs 0.0%), which hints at block or group bookings.

A rate of 100.0% on bookings that carry a deposit is unusual. I am not sure whether these are real guest cancellations or, for example, room blocks that agents booked and later released; the manager should check a sample of them in the reservation system. The adjusted check could not separate the deposit from these other differences (it did not converge). A fair test would assign deposit terms at random within the same channel and lead-time band, so that the two groups differ only in the deposit.

## Robustness: main run and without duplicate rows, side by side

Of the 499 rows analysed, 2 (0.4%) are exact copies of an earlier row in the file. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them).

|  | Main run (all rows) | Without duplicates |
|---|---|---|
| Rows analysed | 499 | 497 |
| Overall cancellation rate | 37.3% | 37.0% |
| Segments high-risk / low-risk / too small | 0 / 1 / 39 | 0 / 0 / 39 |
| H1 result | too small to judge | too small to judge |
| H2 result | too small to judge | too small to judge |
| H3a result | too small to judge | too small to judge |
| H3b result | too small to judge | too small to judge |
| Theory verdict | inconclusive (H1 and H2 cannot both be judged) | inconclusive (H1 and H2 cannot both be judged) |

1 of 44 segment verdicts change without duplicates:

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| deposit_type = No Deposit | low-risk | not flagged | 27.2% | 27.2% |

**Depends on keeping duplicates:** the low-risk flag on `deposit_type = No Deposit`. Its own rate does not move (27.2% both ways), but both duplicate rows are cancelled bookings in the deposit group, so dropping them lowers the overall rate from 37.3% to 37.0% and the gap falls just inside the 10 pp threshold.

**Holds either way:** the overall rate (37.3% / 37.0%), the absence of any high-risk segment, the 39 too-small segments, every hypothesis result and the inconclusive theory verdict. The summary and actions rely on these.

## What this report does not show

These are links between booking characteristics and cancellation, not causes. Nothing here shows that changing a booking's terms would change whether it is cancelled. The main alternative explanation for the only flag (No Deposit, low-risk) and the deposit gap is who books each type: deposit bookings are made far earlier and almost entirely through travel agents / tour operators outside Online TA, and those differences, not the deposit, may account for the gap. The file is also too small to rule out large differences in the segments marked too small to judge; "not flagged" here does not mean "safe".

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Arrival month not analysed.** Every month had fewer than 100 bookings, so seasonality was not checked; the pooled `arrival_month = Other` level is the whole file and is one of the 44 segments.
- **Multiple comparisons.** 44 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

No segment is flagged high-risk, and the only flag depends on keeping duplicates, so none of these is a policy change.

**Prerequisite (not a test):** re-run this analysis on a larger export of the same system, so that segments reach the 400-booking minimum. Until then, treat every segment verdict above as open.

1. **Check, then test, the deposit group** (tied to the No Deposit flag and the deposit trap). First check a sample of the 69 deposit bookings in the reservation system to see whether they are real guest cancellations or released blocks. If they are real, run a randomised test inside travel-agent / tour-operator bookings with long lead times: half of eligible new bookings are offered the current deposit terms (control), half a softer refundable term (treatment). Measure the cancellation rate, how many days before arrival cancellations happen, and net room revenue per booking in each arm.
2. **Reconfirmation test for long-lead bookings** (an exploratory lead, not a flag: lead time 181-365 days at 58.6% and >365 days at 71.4%, both too small to judge). Among bookings made more than 180 days ahead, randomly pick half to receive a reconfirmation message about a month before arrival (treatment); the other half get nothing extra (control). Measure the cancellation rate and how early cancellations come in (earlier cancellations leave more time to resell the room). Run it only if the larger export confirms the lead.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | Saying the deposit gap is "not evidence that a deposit is linked to more cancellations" contradicts the table, which does show a link; what it cannot show is cause. | The deposit trap | Accepted and fixed: the sentence now says the link is real in this file but is not evidence that a deposit makes a booking more likely to be cancelled. | The 100% vs 27.2% gap is a real pattern; it just does not tell you what a deposit does. |
| C2 | Arrival month could not be analysed (every month had fewer than 100 bookings, so all were pooled into one level that is the whole file), yet it was listed as a characteristic and counted among the 44 segments. | Data used, decision rule, Limits | Accepted and fixed: a note under Data used and a Limits bullet now say seasonality was not checked and that one of the 44 segments is the whole file. | This report says nothing about which months cancel more; check that on a larger export. |
| C3 | The adjusted-check cell says "CI includes 0" when there is no CI at all; the model did not converge, and the cell shows an estimate that should not be used. | Low-risk segments table | Accepted and fixed: the table cell is left as the tool wrote it (table numbers are never changed by hand), and a bold note directly below it says the cell is not usable, the model did not converge and the -67.1 pp must be ignored. | Do not quote the adjusted figure for No Deposit. |
| C4 | The list of "largest gaps" left out lead time >365 days, which has a larger gap than two of the listed ones. | High-risk segments section | Accepted and fixed: the list now gives every too-small segment at least 10 pp above the overall rate, in order of gap, with its size. | The leads are complete and ordered; the smallest rest on very few bookings. |
| C5 | "No Deposit is low-risk because it is compared with a group that cancelled every time" misdescribes the rule, which compares with the overall rate. | Low-risk segments note | Accepted and fixed: reworded to say the overall rate it is compared with includes 69 deposit bookings that all cancelled. | The low-risk flag mostly reflects the deposit group pulling the overall rate up. |
| C6 | Action 1 (larger export) is a prerequisite, not a test with a control group; action 3 cited the no-special-requests lead although the test only targets long-lead bookings. | Summary, Actions to test | Accepted and fixed: the larger export is now a separate "Prerequisite (not a test)"; the reconfirmation test cites only the two lead-time bins and is labelled an exploratory lead; the summary's first action is updated to match. | Get more data first; then the deposit test is the first real test. |

## Checks passed

- `validation.json`: passed, with one warning (no currency stated, so money is labelled "in the file's currency (assumed EUR)").
- `source_check.json`: the source file is unchanged (same SHA-256 at the start and end of the run).
- `report_check.json`: passed (numbers traceable to the run's files, no causal wording, required parts present, every critic point answered).

## Assumptions

See `assumptions.md` in this folder.
