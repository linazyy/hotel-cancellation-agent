# Cancellation report: `data/raw/hotels.csv`

## Business question

**Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?**

## Read this first

The critic raised 7 points: 6 accepted and fixed, 1 rejected, 0 still uncertain.

## Summary for the manager

- **Overall rate:** 37.1% of bookings were cancelled (44,194 of 119,204; 95% CI 36.8% to 37.3%). If the 31,980 exact-duplicate rows are not separate bookings, the rate is 27.5% (87,224 rows). Booked revenue on cancelled bookings is 16,721,230 in the file's currency (assumed EUR), before any resale.
- **Top 3 high-risk segments by revenue at risk** (amounts in the file's currency, assumed EUR): (1) bookings with 0 special requests, 47.8% cancelled, 11,517,948 at risk; this flag **depends on keeping duplicates** (33.3%, not flagged, without them); (2) lead time 181-365 days, 55.5% cancelled, 4,419,447 at risk, **high-risk with and without duplicates** (39.7% without); (3) Non Refund deposit, 99.4% cancelled, 3,598,937 at risk, **high-risk with and without duplicates** (94.7% without). Guests with 1 previous cancellation (94.4%) and lead time >365 days (67.7%) are also high-risk both ways.
- **Theory verdict:** not falsified in the main run (long lead time is linked to more cancellations, special requests to fewer). Without duplicates it is inconclusive: the lead-time part holds, the special-requests part does not reach the 10 pp threshold. The adjusted check (holding other characteristics equal) did not converge for any high-risk segment, so I am not sure how much of each flag remains once the others are taken into account.
- **Deposit trap:** Non Refund bookings cancel at 99.4% against 28.4% for No Deposit, but they are a different kind of booking (median lead time 183 days, 62.9% Groups market segment, 93.6% TA/TO, 88.5% Transient customer type, 92.9% duplicate rows), so the gap is not evidence that deposits are associated with cancelling for comparable guests.
- **First action to test:** for bookings made 181 or more days ahead (a flag that holds with and without duplicates), send a reconfirmation request to a random half and compare cancellation rate, cancellation timing and realised revenue with the other half.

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

Several high-risk segments are about booking far ahead or under special terms (long lead times, Non Refund deposits, the Groups market segment), and many of their rows are exact duplicates (from 48.0% to 92.9% for ranks 2 to 6). One possible reading, which I have not checked, is that duplicates are several rooms on one booking. Only for Non Refund does a run file show who books: the deposit table below shows these bookings are mostly in the Groups market segment (62.9%), booked through TA/TO (93.6%) with a median lead time of 183 days, yet 88.5% are customer type Transient, not Group. So Non Refund overlaps with long lead times and the Groups segment; for the lead-time, 0-request, previous-cancellation and meal segments, the run has no table of who books them. The adjusted check, which would show how much of each flag remains with the others held equal, did not converge for any of the eight segments, so I am not sure which of them still stands once the others are taken into account. Guests with 1 previous cancellation are the clearest customer-history signal (94.4%; 76.2% without duplicates).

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

In this file, bookings made far ahead are associated with a higher cancellation rate and bookings with special requests with a lower one, which is the pattern the theory predicts; "not falsified" means the data did not contradict it, not that it is proven. The lead-time part (H1) and the previous-bookings part (H3b) hold with and without duplicate rows. The special-requests part (H2) does not: without duplicates, bookings with 1 and 2+ requests still have lower rates (22.4% and 20.4%) than the overall 27.5%, but not low enough to pass the 10 pp rule, so the theory verdict becomes inconclusive.

## The deposit trap

| deposit_type | segment_level | n | cancel_rate | median_lead_time_days | top_market_segment | top_market_segment_share | top_distribution_channel | top_distribution_channel_share | top_customer_type | top_customer_type_share | duplicate_share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No Deposit | No Deposit | 104,456 | 28.4% | 57 | Online TA | 53.9% | TA/TO | 80.5% | Transient | 73.3% | 17.6% |
| Non Refund | Non Refund | 14,586 | 99.4% | 183 | Groups | 62.9% | TA/TO | 93.6% | Transient | 88.5% | 92.9% |
| Refundable | Refundable | 162 | 22.2% | 169 | Groups | 80.2% | Direct | 60.5% | Transient-Party | 81.5% | 34.0% |

The raw gap (99.4% for Non Refund against 28.4% for No Deposit) compares two different kinds of booking, not the same guests under two deposit rules. Non Refund bookings are mostly in the Groups market segment (62.9%), sold through tour operators and travel agents (TA/TO, 93.6%), booked a median 183 days ahead, and 92.9% of their rows are exact duplicates; by customer type, though, 88.5% are Transient, and customer type Group is itself low-risk (10.1%). No Deposit bookings are mostly in the Online TA segment (53.9%) with a median lead time of 57 days. Long lead times and the Groups segment have high rates on their own, so the gap may come from who books non-refundable rates, from how agent bookings are recorded and released, or from how this file codes the deposit field; a non-refundable rate that is cancelled this often is unusual, and I am not sure the label means what its name says. Without duplicates only 1,037 Non Refund bookings remain (94.7% cancelled). A fair test would assign deposit terms at random among comparable bookings (same channel, segment and lead-time band) and compare their cancellation rates and realised revenue.

## Robustness: main run and without duplicate rows, side by side

Of the 119,204 rows analysed, 31,980 (26.8%) are exact copies of an earlier row in the file. A copy means the same value in all 32 non-personal columns, including the excluded leakage and post-booking columns, which take part only in this check (`src/cancel_agent/clean.py`); two rows of one booking that differ in any of them, such as `reservation_status_date`, are not counted as copies. The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) or repeated records (the second column drops them).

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

**Hold either way:** high-risk for lead time 181-365 and >365 days, Non Refund deposit and 1 previous cancellation; low-risk for lead time 0-7 days, Direct segment and channel, Corporate segment and channel, Transient-Party and Group customers, Complementary, repeat guests, guests with 1 or 2+ previous bookings not cancelled, adr 0-50 and meal Undefined; H1 and H3b supported. **Depend on keeping duplicates:** the high-risk flags for 0 special requests (the largest by revenue at risk), Groups, meal FB and 2+ previous cancellations; the low-risk flags for 1 and 2+ special requests; H2, H3a and the "not falsified" theory verdict. **Appear only without duplicates:** high-risk for adr >200 and party size 4+, low-risk for Contract and Offline TA/TO. The summary and the actions below rely mainly on the flags that hold either way; where they use one that does not (0 special requests in the summary, Groups in action 3), this is labelled.

## What this report does not show

These are links between booking characteristics and cancellations, not causes: nothing here shows that changing lead time, deposit terms or special requests would change how many guests cancel. The main alternative explanation for the top flags is who books them. For Non Refund the deposit table shows it: these bookings come mostly through tour operators and travel agents (TA/TO, 93.6%) in the Groups market segment (62.9%), so their cancellations may reflect how agents hold and release rooms rather than the deposit as such. For long lead times, 0 special requests and the other flags, the run has no table of who books them, so the same explanation is possible but unchecked. The adjusted check that would separate these overlapping characteristics did not converge for any high-risk segment, so I am not sure which flag still stands with the others held equal. The report also cannot tell whether no-shows are coded as cancelled in this file (see `assumptions.md`, point 1).

## Limits

- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds the other recorded characteristics equal, not unrecorded ones.
- **Multiple comparisons.** 68 segments are tested, so a few may pass the rule by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are leads to test, not proof.
- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the CIs too narrow (see the robustness section).
- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.
- **Cancel and rebook.** A guest who cancels and books again (for example to get a lower rate) counts as a cancellation and as revenue at risk, although the stay is kept; the file has no booking or guest ID to link the two.
- **Excluded columns** (see Data used) may carry real information; they were left out to avoid using information recorded after the outcome.

## Actions to test

1. **Reconfirmation for long-lead bookings** (lead time 181-365 and >365 days, high-risk with and without duplicates). Who gets it: a random half of new bookings made 181 or more days before arrival receive a reconfirmation request at a fixed point before arrival chosen by the manager. Who does not: the other half, with the usual communication. Measure: cancellation rate, how far before arrival cancellations happen (earlier ones are easier to resell), and realised revenue per booking.
2. **Extra check for guests with a previous cancellation** (1 previous cancellation: 94.4%, 76.2% without duplicates, high-risk both ways). Who gets it: a random half of new bookings from guests with a previous cancellation are asked to reconfirm or to accept a partial prepayment. Who does not: the other half, under current terms. Measure: cancellation rate, the share of these guests who still complete a booking, and realised revenue, so that fewer cancellations are not bought with lost bookings.
3. **Release deadlines for agent-held rooms** (Non Refund and Groups bookings, which overlap; Groups depends on keeping duplicates). Who gets it: a random half of tour operators and travel agents receive an earlier deadline to release rooms they hold but have not sold. Who does not: the other half, under current terms. Measure: share of block rooms cancelled or released, how far before arrival they are released, and occupancy and revenue on those dates. Before any deposit-policy change, first check with the booking system how "Non Refund" is recorded for these bookings.

## Critic review

These responses were made by the analysing agent, not by a person. Treat still-uncertain items as open questions.

The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and `critic_recompute.py`, unedited.

| ID | The critic's point | Where | Response | What it means for you |
|---|---|---|---|---|
| C1 | The claim that most high-risk segments are agent group bookings made far ahead, and that duplicates are rooms of one group booking, is not supported by any run file except for Non Refund. | High-risk segments paragraph; What this report does not show | Accepted and fixed: both passages now limit the who-books-it explanation to Non Refund, where `deposit_composition.csv` supports it, call the duplicate reading an unchecked possibility, and say the run has no composition table for the other flags. | Treat "who books it" as shown only for Non Refund; for long lead times and the other flags it is an open question. |
| C2 | The deposit table dropped the customer-type columns, which show Non Refund is 88.5% Transient, and "individual" for No Deposit was unsupported. | Deposit trap table and text; Summary | Accepted and fixed: the customer-type columns are restored from `deposit_composition.csv`, the text and summary now say Non Refund is mostly Groups by market segment but 88.5% Transient by customer type, and "individual" is removed. | Non Refund bookings are not simply group bookings; the label needs checking in the booking system before any deposit decision. |
| C3 | Revenue-at-risk amounts in the summary had no currency label. | Summary, top 3 segments | Accepted and fixed: the bullet now says the amounts are in the file's currency, assumed EUR. | Check the currency before quoting these amounts. |
| C4 | "Logistic regression, HC1 errors" is not recorded in any run file. | High-risk segments, sentence under the table | Rejected: the specification is in the tool that wrote `adjusted.csv`: `src/cancel_agent/model.py` line 8 (docstring) and line 38 (`smf.logit(...).fit(..., cov_type="HC1")`). | No change; the description of the adjusted check is accurate. |
| C5 | The sentence saying the summary and actions rely on flags that hold either way was inaccurate: 0 special requests and Groups depend on duplicates. | Robustness section, last paragraph | Accepted and fixed: it now says "rely mainly on" such flags and names the two exceptions, which are labelled where they appear. | The 0-special-requests flag and the Groups part of action 3 hold only if duplicate rows are real bookings. |
| C6 | "Exact duplicate" was not defined; it is judged on all 32 columns, including excluded ones. | Robustness section, first paragraph | Accepted and fixed: the paragraph now states that a copy means the same value in all 32 non-personal columns, including excluded columns used only for this check (`src/cancel_agent/clean.py`), and what that misses. | Some repeated records of one booking may not be caught, so the duplicate count may be a lower bound. |
| C7 | Limits did not cover guests who cancel and rebook. | Limits | Accepted and fixed: a "Cancel and rebook" limit is added. | Cancellation rates and revenue at risk may overstate lost stays. |

## Checks passed

- `validation.json`: passed, no errors; one warning: no currency in `mapping.json`, so money is labelled "in the file's currency (assumed EUR)".
- `source_check.json`: the source file is unchanged (same SHA-256 at the start and end of the run, `7c2ae42a7353...`).
- `report_check.json`: passed (every number traced to a run file, no causal phrases, no structure or critic-table problems).

## Assumptions

See `assumptions.md` in this folder.
