# Cancellation report: `data/derived/variants/smoke.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 10 points: 8 accepted and fixed, 0 rejected, 2 still uncertain.

- C1: before using the 37.3% rate, check that `is_canceled` = 1 includes no-shows in your export.
- C7: before acting on the deposit gap, check how cancelled non-refundable bookings are recorded (the critic counts 68 of the 69 deposit bookings as Non Refund, all cancelled).

## Summary for the manager

- **Overall:** 37.3% of bookings were cancelled (186 of 499; 95% CI 33.1% to 41.6%), with 67,891 of booked revenue on cancelled bookings, in the file's currency (assumed EUR). Without the 2 duplicate rows the rate is 37.0%: this holds either way. No-shows are assumed to be counted as cancelled; this could not be checked. [Uncertain: C1]
- **No high-risk segment.** None of the 43 segments tested is flagged high-risk, so there is no top-3 list by revenue at risk. The main reason is size: this file has only 499 usable bookings, and 39 of the 43 segments have fewer than the 400 bookings needed to judge. This holds with and without duplicates.
- **Theory verdict: inconclusive.** Long lead times (181-365 days: 58.6% cancelled; >365 days: 71.4%) and bookings with special requests (1 request: 20.6%; 2+: 19.4%) point in the expected directions, but every one of these groups is too small to judge. I am not sure the pattern would hold in a larger file.
- **Deposit trap:** the 69 bookings with a deposit (Non Refund and Refundable, pooled as "Other") were all cancelled (100.0%), against 27.2% for No Deposit. These are a different kind of booking (median lead time 192 days against 66, none from Online TA), so the gap is not evidence that deposits cause cancellations. A 100.0% rate is unusual: check how cancelled deposit bookings are recorded before relying on it. [Uncertain: C7]
- **First thing to do:** before any test, re-run this analysis on a larger export (several thousand bookings) and check how deposit bookings and no-shows are coded; the only flag here (No Deposit as low-risk) disappears when the 2 duplicate rows are removed. The first test to run is the long-lead reconfirmation test under "Actions to test".

## Data used

Rows analysed: **499** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr, weekend_nights, week_nights, adults, children, babies. Missing from this file: nights (there is no total-nights column; stay length is derived from weekend + week nights and analysed as nights_bin).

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

**37.3%** of bookings were cancelled (186 of 499; 95% CI 33.1% to 41.6%). Booked revenue on cancelled bookings (adr x nights, before any rebooking): **67,891** in the file's currency (assumed EUR). The outcome column `is_canceled` = 1 is assumed to include no-shows (the file also records a No-Show status, which is excluded as leakage); this could not be checked from the run's files. [Uncertain: C1]

Decision rule: a segment is **high-risk** if its rate is at least 10 pp above the overall rate and its 95% CI lies above it; **low-risk** is the mirror image; segments with fewer than 400 bookings are **too small to judge**. 43 segments tested: 0 high-risk, 1 low-risk, 39 too small to judge, and the rest (is_repeated_guest = No, previous_bookings_not_canceled_bin = 0, previous_cancellations_bin = 0) judged but not flagged.

## High-risk segments, ranked by revenue at risk

No segment is flagged high-risk.

The adjusted check is meant to hold every other characteristic equal (logistic regression, HC1 errors); it is associational, not causal. In this run the only adjusted check (deposit_type = No Deposit) did not converge, so it produced no estimate and nothing was held equal.

There are no top segments to describe. With 499 bookings, 39 of the 43 segments are below the 400 bookings needed to judge, and none of the remaining ones has a rate 10 pp or more above the overall 37.3%. Some small groups have high rates (for example 93.3% of the 30 bookings from guests with 1 previous cancellation, and 100.0% of the 69 bookings with a deposit), but they are too small to judge, so treat them as questions for a larger file, not findings.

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

The theory is neither supported nor contradicted here: every bin has fewer than 400 bookings, so none can be judged. The raw rates mostly point the way the theory expects (long-lead bookings cancel more often than the overall 37.3%, bookings with special requests less often), but with 14 to 131 bookings per bin these differences could be chance. The H3a and H3b bins are tiny (1 to 30 bookings), and the 2+ previous cancellations bin has a single booking, so I am not sure what past behaviour says in this file.

## The deposit trap

| deposit_type | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|
| No Deposit | 430 | 27.2% | 66 | Online TA | 54.9% | TA/TO | 77.7% | 0.0% |
| Other | 69 | 100.0% | 192 | Other | 100.0% | TA/TO | 94.2% | 2.9% |

The raw gap is large: every one of the 69 deposit bookings ("Other" pools Non Refund and Refundable, each under 100 bookings) was cancelled, against 27.2% of No Deposit bookings. [Uncertain: C7] That does not show that asking for a deposit would change whether the same guest cancels. The two groups are booked by different customers: deposit bookings were made much earlier (median 192 days before arrival against 66), none came through Online TA (100.0% fall in the pooled "Other" market segments), and 94.2% came through TA/TO. My guess, not shown by any file in this run, is that some of these long-lead bookings are blocks held by agents or groups and released together, whatever the deposit terms. A 100.0% rate is also unusual enough that I am not sure it is recorded the same way as for other bookings; the manager should check how cancelled deposit bookings are coded. The adjusted check could not separate deposit from the other characteristics (the model did not converge, most likely because every deposit booking cancelled). A fair test would randomly assign deposit terms within the same channel, market segment and lead time, and compare cancellation rates and net revenue.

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

1 of 43 segment verdicts change without duplicates:

| Segment | Verdict (all rows) | Verdict (no duplicates) | Rate (all) | Rate (no dup.) |
|---|---|---|---|---|
| deposit_type = No Deposit | low-risk | not flagged | 27.2% | 27.2% |

**Depends on keeping duplicates:** the only flag in the report, No Deposit as low-risk. Its own rate is 27.2% in both runs; what changes is the overall rate (37.3% to 37.0%), which moves the gap just under the 10 pp threshold (it is -10.1 pp in the main run). So this flag sits on the edge of the rule and should not be relied on.

**Holds either way:** an overall cancellation rate of 37.3% (37.0% without duplicates), no high-risk segment, all four hypotheses too small to judge, and an inconclusive theory verdict. The summary and actions rely on these.

## What this report does not show

This report shows links, not causes, and in this file even the links are weak: almost every segment is too small to judge. The largest raw gap, deposit against no deposit, may be explained largely by who books each type (deposit bookings are made much earlier and come from the pooled "Other" market segments; no online-agency booking had a deposit), but this file cannot separate the two: the adjusted check did not converge, so an association with the deposit itself can be neither shown nor ruled out. I am not sure which explanation is right. The report also cannot say anything about seasonality, because no arrival month has 100 bookings in this file, or about columns that were excluded as possibly recorded after arrival.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check would hold the other recorded characteristics equal, not unrecorded ones, and in this run it could not be estimated (the model did not converge).
- **No-shows.** `is_canceled` = 1 is assumed to include no-shows; this could not be checked. If it does not, the cancellation rate understates lost bookings. [Uncertain: C1]
- **Multiple comparisons.** 43 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

No segment is flagged high-risk, and the one low-risk flag depends on keeping duplicates, so none of these actions rests on a firm finding. They are tests that would also produce the data this file lacks.

**Before testing (a precondition, not a test):** re-run this analysis on the full bookings history, and check how no-shows and cancelled deposit bookings are coded. Most segments here are below the 400 bookings needed to judge, so a larger file is the cheapest way to learn whether the long-lead and special-request patterns are real.

1. **Long-lead reconfirmation test (lead, not a flag: lead time 181-365 days, 58.6% of 99 bookings, too small to judge).** Randomly split new bookings made more than 180 days ahead into two halves: one gets a reconfirmation message some weeks before arrival, the other (control) gets nothing. Measure the cancellation rate, how early cancellations arrive (earlier ones can be resold), and net room revenue in each half.
2. **Deposit terms test, within the same kind of booking.** [Uncertain: C7] For travel-agent and group bookings made well ahead of arrival, randomly offer half the standard terms and half a deposit or non-refundable option. Compare cancellation rates and net revenue between the two halves. Only a randomised comparison like this can tell whether deposit terms change cancellation rates for the same kind of guest; the raw gap above cannot.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | The report never says whether no-shows count as cancelled, although the file records a No-Show status. | Summary, Overall cancellation rate, Limits | Still uncertain: I added the assumption to the summary, the overall-rate section and the Limits, but the rate itself is unchanged and the coding cannot be checked from the run's files (the status column is excluded as leakage). | Check with whoever exports the file that `is_canceled` = 1 includes no-shows; if it does not, the 37.3% understates lost bookings. |
| C2 | "Missing from this file: nights" reads as if stay length was not analysed. | Data used | Accepted and fixed: the sentence now says there is no total-nights column and that stay length is derived from weekend + week nights and analysed as nights_bin. | Stay length was analysed; all its bins are too small to judge. |
| C3 | The segment counts leave out the segments judged but not flagged, so they do not add up to 43. | Overall cancellation rate (decision rule) | Accepted and fixed: the sentence now names the three judged-but-not-flagged segments. | No change to any verdict. |
| C4 | The text says the adjusted check holds other characteristics equal, but the only adjusted check did not converge. | High-risk segments; Limits | Accepted and fixed: both sentences now say the adjusted check could not be estimated in this run. | Nothing in this report is adjusted for other characteristics. |
| C5 | "Does not mean ... is associated with" is wrong: the data do show an association; what they cannot show is an effect. | Deposit trap; Actions to test | Accepted and fixed: both sentences now say the data cannot show that deposit terms would change whether the same kind of guest cancels. | The deposit gap is a real association in this file, not evidence of an effect. |
| C6 | "Such as groups and offline tour operators" and "blocks released in bulk" are not shown by any run file. | Deposit trap | Accepted and fixed: the market-segment examples were removed and the block-release idea is now labelled as my guess, not shown by any file. | Treat the block-release explanation as a hypothesis to check with sales staff. |
| C7 | Pooling hides that, by the critic's recomputation, 68 of the 69 deposit bookings are Non Refund, which makes the coding check more pressing. | Summary; Deposit trap; Actions | Still uncertain: the split is not in any file written by the pipeline, so I left the pooled text as it is. I added the coding check to the summary and to the precondition before testing. | Before acting on the deposit gap, check how cancelled non-refundable bookings are recorded and whether their deposits were kept. |
| C8 | "Most likely explained by who books each type, not by the deposit itself" overstates the evidence, and the line about online-agency guests was inaccurate. | What this report does not show | Accepted and fixed: the sentence now says the gap may be explained largely by who books each type, that this file cannot separate the two, and that no online-agency booking had a deposit. | Neither a deposit effect nor its absence is shown here. |
| C9 | Action 1 (re-run on more data) is not a test with a control group. | Actions to test | Accepted and fixed: the re-run is now a precondition before testing, and the two numbered actions are randomised tests with a control group; the long-lead test keeps its "lead, not a flag" label. | Get the larger file first, then run the tests. |
| C10 | The Checks passed line pointed to a report_check result that was not in the report. | Checks passed | Accepted and fixed: the line now records the final report_check result. | See "Checks passed" and "Read this first". |

## Checks passed

- `validation.json`: passed, no errors; one warning: no currency stated, so money is labelled "in the file's currency (assumed EUR)".
- `source_check.json`: the source file is unchanged (same SHA-256 at the start and end of the run, `dcfd726b2575...`).
- `report_check.json`: passed on this final report after the critic round (0 untraceable numbers, 0 causal phrases, 0 structure problems, 0 critic problems).

## Assumptions

See `assumptions.md` in this folder.
