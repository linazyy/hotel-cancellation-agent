# Cancellation report: `data/derived/variants/smoke.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 4 points: 4 accepted and fixed, 0 rejected, 0 still uncertain.

**Not sure:** why all 68 Non Refund bookings show as cancelled (100.0%). Check in the booking system whether these are genuine cancellations or a feature of how non-refundable bookings are recorded or exported, before reading anything into the deposit gap.

**Not sure:** whether `is_canceled` = 1 means "cancelled, including no-shows" in this file. Check the export's documentation or the booking system; if the coding differs, every rate in this report changes.

## Summary for the manager

- **Overall rate:** 37.3% of bookings were cancelled (186 of 499; 95% CI 33.1% to 41.6%). Booked revenue on cancelled bookings: 67,891 in the file's currency (assumed EUR), before any rebooking.
- **High-risk segments:** none. No segment is flagged high-risk, so there is no top 3 by revenue at risk. The file is small: 39 of the 43 segments tested have fewer than 400 bookings and are too small to judge, so "no flag" here means "not enough data", not "no risk".
- **Theory verdict: inconclusive (H1 and H2 cannot both be judged).** Every hypothesis bin is too small to judge.
- **Deposit trap:** the only flag is deposit_type = No Deposit as **low-risk** (27.2% vs 37.3% overall), and it is the mirror image of the other deposit types: all 68 Non Refund bookings were cancelled (100.0%, `deposit_composition.csv`). This flag **depends on keeping duplicate rows** (it is "not flagged" without them), and its adjusted check did not converge, so it is unadjusted. It is not evidence that deposits are linked to fewer or more cancellations in general.
- **First step:** before testing anything, run the analysis on a larger export, and check why every Non Refund booking is cancelled (see Actions). No conclusion in this report holds both with and without duplicates *and* points to a segment to act on; the one flag (No Deposit, low-risk) depends on keeping duplicates.

## Data used

Rows analysed: **499** after the filters below. Characteristics found: hotel, lead_time, deposit_type, market_segment, distribution_channel, customer_type, is_repeated_guest, previous_cancellations, previous_bookings_not_canceled, meal, special_requests, arrival_month, adr. Stay and party fields (used for nights, party size and revenue at risk): weekend_nights, week_nights, adults, children, babies. Missing from this file: nights as a single total-stay column; it is derived as weekend + week nights and analysed as nights_bin.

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

Adjusted check (logit; HC1 robust errors; average marginal effect of the segment indicator (statsmodels)): 0 of 1 fits converged. Had it converged, it would have held only coarse versions of the other characteristics equal (see the merges below: lead time, for example, was cut to two groups, 91-180 days against all other lead times, and previous cancellations, previous bookings and repeat guest to one level each), so it could not have held lead time equal; it is associational, not causal. In this run it gave no result. For the 1 that did not converge there is no adjusted result, so those flags are unadjusted. To let the model converge, these control levels were merged into their characteristic's most common level, in the model only: adr_bin=0-50 (n 52, 19.2% cancelled) into >50-100; adr_bin=>150-200 (n 47, 38.3% cancelled) into >50-100; adr_bin=>200 (n 19, 47.4% cancelled) into >50-100; customer_type=Other (n 21, 28.6% cancelled) into Transient; is_repeated_guest=Yes (n 17, 11.8% cancelled) into No; lead_time_bin=0-7 (n 78, 6.4% cancelled) into 31-90; lead_time_bin=181-365 (n 99, 58.6% cancelled) into 31-90; lead_time_bin=8-30 (n 66, 24.2% cancelled) into 31-90; lead_time_bin=>365 (n 14, 71.4% cancelled) into 31-90; nights_bin=5-7 (n 91, 28.6% cancelled) into 0-2; nights_bin=>7 (n 23, 34.8% cancelled) into 0-2; party_size_bin=3 (n 45, 42.2% cancelled) into 2; party_size_bin=4+ (n 19, 26.3% cancelled) into 2; previous_bookings_not_canceled_bin=1 (n 3, 33.3% cancelled) into 0; previous_bookings_not_canceled_bin=2+ (n 10, 0.0% cancelled) into 0; previous_cancellations_bin=1 (n 30, 93.3% cancelled) into 0; previous_cancellations_bin=2+ (n 1, 0.0% cancelled) into 0; special_requests_bin=2+ (n 72, 19.4% cancelled) into 0.

There is nothing to rank: no segment clears the high-risk rule. The only flag in the file is the low-risk one below (deposit_type = No Deposit). Its adjusted check is the one fit that did not converge (0 of 1 converged), so it has no adjusted result and stays an unadjusted flag. Who books it (`flag_composition.csv`): 54.9% come through the Online TA market segment, 77.7% through the TA/TO channel and 73.3% are Transient customers, with a median lead time of 66 days. The Non Refund bookings it is compared with differ on several columns (`deposit_composition.csv`). **Market segment** separates them most: 54.9% of No Deposit bookings are Online TA, while 100.0% of Non Refund bookings fall in the pooled "Other" market segment, so none is in Online TA. **Lead time** differs too: median 201 days for Non Refund vs 66 days for No Deposit. **Channel and customer type** have the same leading level in both groups but a higher share among Non Refund: TA/TO 95.6% vs 77.7%, Transient 85.3% vs 73.3%. Market segment and lead time, rather than the deposit itself, could be what goes with the gap: a possible reading, not checked.

![Flagged segments](fig_segments.png)

## Low-risk segments

| Segment | Bookings | Cancel rate | 95% CI | vs overall | Revenue at risk, in the file's currency (assumed EUR) | Duplicate rows | Adjusted check (AME, 95% CI) | Verdict without duplicates |
|---|---|---|---|---|---|---|---|---|
| deposit_type = No Deposit | 430 | 27.2% | 23.2% to 31.6% | -10.1 pp | 52,197 | 0.0% | not estimable (model did not converge) | not flagged |

## Too small to judge

distribution_channel = TA/TO (n = 399), customer_type = Transient (n = 373), meal = BB (n = 387), special_requests_bin = 0 (n = 296), party_size_bin = 2 (n = 335), market_segment = Online TA (n = 236), hotel = City Hotel (n = 323), hotel = Resort Hotel (n = 176), market_segment = Other (n = 263), lead_time_bin = 31-90 (n = 133), adr_bin = >100-150 (n = 147), nights_bin = 3-4 (n = 187), lead_time_bin = 91-180 (n = 109), nights_bin = 5-7 (n = 91), adr_bin = >50-100 (n = 234), lead_time_bin = 181-365 (n = 99), party_size_bin = 3 (n = 45), meal = Other (n = 112), deposit_type = Other (n = 69), nights_bin = 0-2 (n = 198), adr_bin = >200 (n = 19), nights_bin = >7 (n = 23), special_requests_bin = 2+ (n = 72), adr_bin = >150-200 (n = 47), special_requests_bin = 1 (n = 131), distribution_channel = Other (n = 100), previous_cancellations_bin = 1 (n = 30), party_size_bin = 1 (n = 100), customer_type = Transient-Party (n = 105), lead_time_bin = 8-30 (n = 66), customer_type = Other (n = 21), previous_bookings_not_canceled_bin = 1 (n = 3), party_size_bin = 4+ (n = 19), adr_bin = 0-50 (n = 52), lead_time_bin = >365 (n = 14), lead_time_bin = 0-7 (n = 78), is_repeated_guest = Yes (n = 17), previous_cancellations_bin = 2+ (n = 1), previous_bookings_not_canceled_bin = 2+ (n = 10)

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

No hypothesis can be judged: every bin has fewer than 400 bookings (the largest is 131), so the theory is neither supported nor contradicted by this file. The raw rates of H1 (58.6% and 71.4%) are above the overall 37.3% and those of H2 (20.6% and 19.4%) are below it, which is the direction the theory expects, but on these sample sizes that is a pattern to re-check on more data, not a result. H3a and H3b mix directions (for example 93.3% for 1 previous cancellation but 0.0% for 2+, on a single booking), which shows how unstable rates are at these sizes.

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | top_customer_type | top_customer_type_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 430 | 27.2% | 66 | Online TA | 54.9% | TA/TO | 77.7% | Transient | 73.3% | 0.0% |
| Non Refund | Other | 68 | 100.0% | 201 | Other | 100.0% | TA/TO | 95.6% | Transient | 85.3% | 2.9% |
| Refundable | Other | 1 | 100.0% | 169 | Other | 100.0% | Other | 100.0% | Transient-Party | 100.0% | 0.0% |

Read naively, the table says bookings that pay a non-refundable deposit cancel far more (100.0% vs 27.2%). That gap is not evidence that a deposit is linked to cancelling in any causal sense. The two groups are booked differently: Non Refund bookings have a median lead time of 201 days against 66 days for No Deposit, and they all fall in a single market-segment level (100.0% "Other", against 54.9% Online TA among No Deposit bookings). That "Other" pools every market segment with fewer than 100 bookings, so this table cannot say which original market segment they come from. TA/TO and Transient lead in both groups, but with a higher share among Non Refund (TA/TO 95.6% vs 77.7%, Transient 85.3% vs 73.3%). A 100.0% rate on 68 bookings is also unusual: I am not sure whether these are genuine cancellations or a feature of how such bookings are recorded or exported. A fair test would compare deposit terms *within* the same kind of booking (same channel, market segment and lead-time band), with the deposit condition assigned at random, not compare the groups as they were booked.

## Robustness: main run and without duplicate rows, side by side

Of the 499 rows analysed, 2 (0.4%) are exact copies of an earlier row in the file. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them). A copy means the same value in every non-personal column of the file, including columns excluded from the analysis, which take part in this check only: without a booking ID, matching the whole row avoids merging different bookings that only look alike on the analysed columns. Sensitivity check: on the analysed columns alone, 3 rows would count as copies.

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

**Depends on keeping duplicates:** the only flag, deposit_type = No Deposit as low-risk. Its own rate stays at 27.2%, but without duplicates the overall rate falls to 37.0%, so the gap no longer reaches the 10 pp threshold. It also has no adjusted result (the model did not converge). **Holds either way (duplicates only):** that no segment is high-risk; every hypothesis result (all too small to judge); the theory verdict (inconclusive); and the 39 segments too small to judge. None of these points to a segment to act on, so the summary and the action below rest on the one flag that depends on keeping duplicates, and it is labelled as such.

## What this report does not show

These are links, not causes. The one flag (No Deposit, low-risk) compares groups that are booked differently: the main alternative explanation is who books them: through which market segment (54.9% Online TA among No Deposit, 100.0% pooled "Other" among Non Refund) and how far ahead (median lead time 66 days for No Deposit vs 201 days for Non Refund, `deposit_composition.csv`), not the deposit condition itself. The report also cannot say which characteristics go with high cancellation rates in these two hotels: with 499 bookings, 39 of the 43 segments are below the 400-booking minimum, and arrival month could not be analysed at all. The report also relies on `is_canceled` = 1 meaning "cancelled, including no-shows"; I am not sure this file uses that coding, since the only evidence is the column name and its two values (0 and 1). See `assumptions.md`.

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check would hold coarse versions of the other recorded characteristics equal if it converged (in this run it did not), and never unrecorded ones.
- **Multiple comparisons.** 43 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

There is no high-risk segment to target, so there is no cancellation-reduction test this file can justify. What it supports:

1. **Before any test: get more data and check the Non Refund records.** Re-run this analysis on a full export (this one has 499 bookings, and 39 of 43 segments are too small to judge). In the booking system, check why all 68 Non Refund bookings show as cancelled (100.0%). These are checks, not tests: they decide whether any test is worth running.
2. **Test, only if a deposit policy change is on the table (target: deposit_type = No Deposit; depends on keeping duplicates).** Do not move No Deposit bookings onto non-refundable terms on the strength of the 27.2% vs 100.0% gap. If such a change is considered, test it: among new bookings that would today get No Deposit terms, randomly offer half a non-refundable rate (treatment) and keep half on No Deposit (control), within the same channel and lead-time band. Measure the cancellation rate, the booking conversion rate (whether guests still book) and net revenue per offer, in the file's currency (assumed EUR). This target depends on keeping duplicates: without them No Deposit is not flagged.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | The adjusted check was described as holding "every other characteristic equal", but it gave no result, and 18 control levels were merged to try to fit it (lead time cut to two groups), so it could not have held lead time equal. | High-risk segments (adjusted-check paragraph); Limits | Accepted and fixed: both sentences now say it would hold only coarse versions of the other characteristics equal if it converged, name the lead-time merge, and say it gave no result in this run. | The No Deposit flag has no adjustment at all; treat it as a raw comparison. |
| C2 | Composition overstated: channel and customer type were called "similar" / "not separating" although their shares differ, and market segment, which separates the groups most, was left out. | High-risk segments (who books it); The deposit trap; What this report does not show | Accepted and fixed: the text now gives the shares for all three columns (market segment 54.9% Online TA vs 100.0% pooled "Other"; TA/TO 77.7% vs 95.6%; Transient 73.3% vs 85.3%) and names market segment and lead time as the columns that separate the groups. | No Deposit and Non Refund bookings come from different market segments and are booked further ahead, so the deposit gap says little about deposits. |
| C3 | "in this hotel" is unclear: the file has two hotels. | What this report does not show | Accepted and fixed: now "in these two hotels". | None beyond clarity. |
| C4 | "Missing from this file: nights" is unclear, since nights is derived and analysed; stay and party fields were listed as characteristics. | Data used | Accepted and fixed: the line now says there is no total-stay column, that nights is derived as weekend + week nights and analysed as nights_bin, and lists stay and party fields separately. | Nights were analysed; nothing is missing from the analysis. |

## Checks passed

- `validation.json`: passed, no errors; 1 warning: no currency in `mapping.json`, so money is labelled "in the file's currency (assumed EUR)". 1 row (a booking with 0 guests) was removed by the cleaning rules.
- `source_check.json`: the source file is unchanged (SHA-256 `dcfd726b2575...` at the start and end of the run).
- `report_check.json`: passed after the critic review (no untraceable numbers, no causal phrases, no structure or critic-table problems).

## Assumptions

See `assumptions.md` in this folder.
