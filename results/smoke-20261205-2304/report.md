# Cancellation report: `data/derived/variants/smoke.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 7 points: 7 accepted and fixed, 0 rejected, 0 still uncertain.

## Summary for the manager

- **Overall rate:** 37.3% of bookings were cancelled (186 of 499; 95% CI 33.1% to 41.6%), with 67,891 of booked revenue on cancelled bookings, in the file's currency (assumed EUR). This holds without duplicate rows too (37.0% on 497 rows).
- **High-risk segments:** none. This file is small: with the 400-booking minimum, 39 of the 43 segments are too small to judge, and none of the rest is high-risk. The largest gaps (for example lead time 181-365 days at 58.6%, or no special requests at 49.0%) are in segments too small to judge, so they are leads, not findings.
- **Theory verdict:** inconclusive (H1 and H2 cannot both be judged), with and without duplicates. Every hypothesis bin is too small to judge.
- **Deposit trap:** "No Deposit" bookings cancel at a lower rate (27.2%) than the rest, but the rest are almost all non-refundable bookings (68 of 69), which all cancelled and are booked very differently (median lead time 201 days vs 66, 95.6% through TA/TO). This is not evidence that deposits are linked to cancelling by themselves, and the "No Deposit" low-risk flag disappears without duplicate rows.
- **First step:** re-run this analysis on the full bookings export before acting; if it confirms the long-lead-time gap, the first test is a reconfirmation contact for bookings made more than 180 days ahead, against a control group (see Actions to test).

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

There is nothing to summarise here: no segment meets the high-risk rule. That is mainly a matter of file size. With 499 bookings and a 400-booking minimum, only segments that cover most of the file can be judged, and those are by construction close to the overall rate. The segments with the largest gaps above the overall rate (lead time 181-365 days, 58.6% on 99 bookings; no special requests, 49.0% on 296 bookings; one previous cancellation, 93.3% on 30 bookings) are all too small to judge. I am not sure whether they would be flagged on a larger file.

## Low-risk segments

The adjusted check holds every other characteristic equal (logistic regression, HC1 errors, as set in `src/cancel_agent/model.py`); it is associational, not causal.

![Flagged segments: in this file only the low-risk No Deposit flag](fig_segments.png)

*Figure: the only flagged segment in this file, deposit_type = No Deposit (low-risk). No segment is high-risk.*

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| deposit_type = No Deposit | 430 | 27.2% | 23.2% to 31.6% | -10.1 pp | 52,197 | 0.0% | not estimable (model did not converge) | not flagged |

This is the only flagged segment, and it is fragile: it sits just past the 10 pp threshold (-10.1 pp), the adjusted check could not be estimated (the model did not converge), and it is no longer flagged once the 2 duplicate rows are dropped. The flag compares No Deposit with the overall rate (37.3%), which includes No Deposit itself; the rest of the file, which pulls the overall rate up, is the 69 bookings with another deposit type, all of which were cancelled (see The deposit trap). I am not sure the model failure is linked to that 100% rate, but it is a likely candidate.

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

The theory can be neither supported nor rejected on this file: every hypothesis bin has fewer than 400 bookings. The raw rates point in the expected direction for H1 (58.6% and 71.4% against 37.3% overall) and H2 (20.6% and 19.4%), but with so few bookings per bin these are hints, not results, and I am not sure they would survive on a larger file. H3a's 2+ bin has a single booking, so it says nothing.

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 430 | 27.2% | 66 | Online TA | 54.9% | TA/TO | 77.7% | 0.0% |
| Non Refund | Other | 68 | 100.0% | 201 | Other | 100.0% | TA/TO | 95.6% | 2.9% |
| Refundable | Other | 1 | 100.0% | 169 | Other | 100.0% | Other | 100.0% | 0.0% |

The raw gap is large (27.2% for No Deposit against 100.0% for the 68 Non Refund bookings), but these are different kinds of booking, not the same booking with different terms. Non Refund bookings are made much further ahead (median 201 days against 66), come 95.6% through TA/TO, and none comes through the Online TA segment (all are in the pooled "Other" market segments), while 54.9% of No Deposit bookings are Online TA. In this file, long lead times (181-365 days: 58.6% on 99 bookings) and the TA/TO channel (399 bookings) show higher raw rates than the overall 37.3%, but both are too small to judge under the report's rule; so it is plausible, not shown, that the deposit type mostly marks *who* is booking. A 100% cancellation rate on non-refundable bookings is also unusual: I am not sure whether these rows are real guest bookings or, for example, blocks held by tour operators and released; the manager should check how they are recorded. A fair test would offer different deposit terms at random to comparable bookings (same channel and lead-time band) and compare cancellation rate and net revenue kept.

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

**Depends on keeping duplicates:** the only flag in the report, deposit_type = No Deposit as low-risk. Its own rate does not change (27.2% either way); what changes is the overall rate it is compared with (37.3% to 37.0%), since both duplicate rows are cancelled bookings in the deposit "Other" group (69 to 67 bookings), which moves the gap just under the 10 pp threshold. **Holds either way:** the overall rate (37.3% / 37.0%), the absence of any high-risk segment, every hypothesis result (too small to judge) and the theory verdict (inconclusive). The summary and actions rely on these.

## What this report does not show

These are links, not causes. No characteristic here has been shown to make guests cancel, and with no high-risk segment the report does not even show a reliable link above the overall rate. The one flag (No Deposit as low-risk) has a clear alternative explanation: the bookings it is compared with are a distinct group, non-refundable bookings made far ahead through tour-operator channels, all of which cancelled. The difference may reflect who books each deposit type and how those bookings are recorded, not the deposit terms. The hints in small segments (long lead time, no special requests, a previous cancellation) may also reflect who books them, for example tour-operator or group business, rather than anything about the booking itself.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 43 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out because they may be recorded at or after arrival or cancellation, or can change after booking.
- **No-shows.** The file's `is_canceled = 1` is assumed to include no-shows, as the data contract requires; this was not verified (the column that would show it, `reservation_status`, is excluded as leakage). If no-shows are coded 0, the overall rate and every segment rate are understated.

## Actions to test

No segment is flagged high-risk, and the one low-risk flag depends on keeping duplicates, so none of these actions rests on a firm finding. Step zero is to re-run this analysis on the full bookings export: with 499 rows, 39 of 43 segments are too small to judge.

1. **Reconfirmation for long-lead bookings** (lead: lead time 181-365 days, 58.6% on 99 bookings, too small to judge). Run this test only if the re-run on the full export flags that segment as high-risk. Who gets it: a random half of new bookings made more than 180 days before arrival receive a reconfirmation contact a set time before arrival. Who does not: the other half, handled as today. Measure: cancellation rate, how close to arrival cancellations happen, and net revenue kept per booking.
2. **Deposit terms, tested fairly** (lead: the deposit gap and the No Deposit low-risk flag, which depends on duplicates). Who gets it: within one channel and lead-time band, a random half of bookers are offered a non-refundable rate at a discount next to the flexible rate. Who does not: the other half see only today's offer. Measure: share choosing non-refundable, cancellation rate, and net revenue kept, per group. Before this, check how the 68 Non Refund bookings that all cancelled are recorded.
3. **Inviting special requests** (lead: no special requests, 49.0% on 296 bookings, against 20.6% and 19.4% for 1 and 2+, all too small to judge). Run this test only if the re-run on the full export flags no special requests as high-risk. Who gets it: a random half of new bookings get a confirmation message inviting them to add preferences. Who does not: the other half get the standard confirmation. Measure: cancellation rate and share adding a request. Even if cancellations differ, I am not sure that would show requests matter by themselves rather than which guests reply.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | The deposit section stated as a finding that long lead time and tour-operator channels are associated with cancelling, but both are too small to judge in this file. | The deposit trap | Accepted and fixed: the sentence now says these groups show higher raw rates but are too small to judge, so the "who books" explanation is plausible, not shown. | The deposit explanation is a reasonable reading, not a proven one. |
| C2 | Actions 1 and 3 rest on segments too small to judge, without saying they depend on the full-data re-run. | Actions to test | Accepted and fixed: both actions now say to run the test only if the re-run on the full export flags that segment as high-risk. | Do not launch tests 1 or 3 on this file's evidence alone. |
| C3 | "Its comparison group is the 69 bookings with another deposit type" misstates the rule, which compares with the overall rate. | Low-risk segments | Accepted and fixed: the sentence now says the flag compares with the overall rate (37.3%), and that the other 69 bookings are what pull that rate up. | The flag is measured against the whole file, not against non-refundable bookings. |
| C4 | The adjusted-check sentence and the "Flagged segments" figure sat under High-risk segments, where nothing is flagged; HC1 not traceable to a run file. | High-risk / Low-risk segments | Accepted and fixed: the sentence and figure moved to Low-risk segments, the figure is captioned as the only (low-risk) flag, and the HC1 statement now names its source, `src/cancel_agent/model.py`. | The figure shows the No Deposit low-risk flag only. |
| C5 | The report_check line pointed to a file not yet in the folder. | Checks passed | Accepted and fixed: the line now gives the report_check result. | See Checks passed for the result. |
| C6 | The Limits bullet described all excluded columns as recorded after the outcome, which is only true for some. | Limits | Accepted and fixed: the bullet now says "recorded at or after arrival or cancellation, or can change after booking". | No change to any finding. |
| C7 | The report never said no-shows are assumed to be coded as cancelled, unverified. | Limits | Accepted and fixed: a Limits bullet now states the assumption and what happens to the rates if it is wrong. | If your system codes no-shows as not cancelled, every rate here is understated. |

## Checks passed

- `validation.json`: passed, 0 errors, 1 warning (no currency in the mapping, so money is labelled "in the file's currency (assumed EUR)").
- `source_check.json`: the source file is unchanged (same SHA-256 at the start and end of the run, dcfd726b2575...).
- `report_check.json`: passed (every number traced to a run file, no causal phrases, no structure or critic-table problems).

## Assumptions

See `assumptions.md` in this folder.
