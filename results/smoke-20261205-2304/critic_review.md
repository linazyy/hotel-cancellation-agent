# Critic review of results/smoke-20261205-2304

Files read: `report.md`, `mapping.json`, `assumptions.md`, `config.json`, `overall.json`, `overall_dedup.json`, `segments.csv`, `segments_dedup.csv`, `dedup_comparison.csv`, `hypotheses.csv`, `hypotheses_dedup.csv`, `deposit_composition.csv`, `adjusted.csv`, `clean_log.json`, `clean_log_dedup.json`, `validation.json`, `source_check.json`, `fig_segments.png`, and `docs/data-contract.md`. Source data read only through `critic_recompute.py` (19 mapped columns; `dropped_pii` is empty).

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1-5 | Title, business question | overall.json `business_question` | OK |
| 13 | 37.3%, 186 of 499, CI 33.1%-41.6% | overall.json `overall_rate`, `cancellations`, `rows`, `overall_ci_low/high` | OK |
| 13 | 67,891 booked revenue on cancelled bookings, "in the file's currency (assumed EUR)" | overall.json `revenue_at_risk` = 67,890.98 | OK |
| 13 | 37.0% on 497 rows without duplicates | overall_dedup.json `overall_rate`, `rows` | OK |
| 14 | 39 of 43 too small, none of the rest high-risk | overall.json `segments_too_small`, `segments_tested`, `segments_high_risk` | OK |
| 14 | lead time 181-365 at 58.6%; no special requests at 49.0%; both too small | segments.csv rows `lead_time_bin,181-365` and `special_requests_bin,0` | OK |
| 15 | Theory verdict inconclusive, with and without duplicates; every bin too small | overall.json / overall_dedup.json `theory_verdict`; hypotheses.csv `verdict` | OK |
| 16 | No Deposit 27.2%; rest 68 of 69 Non Refund, all cancelled; median lead 201 vs 66; 95.6% TA/TO | deposit_composition.csv; segments.csv `deposit_type,Other` (69/69) | OK |
| 16 | Low-risk flag disappears without duplicates | dedup_comparison.csv row `deposit_type,No Deposit` | OK |
| 17 | Re-run first; reconfirmation test against a control group, conditional on confirmation | (action, tied to a too-small lead) | OK (see C2 for lines 176-180) |
| 21 | 499 rows; characteristics found; missing none | clean_log.json `rows_final`; mapping.json `fields`, `missing_fields` | OK |
| 25 | arrival_month: every level < 100, pooled into one level | overall.json `characteristics_not_analysable`; recompute: largest raw month = 65 | OK |
| 27-47 | Field mapping table | mapping.json `fields` | OK (copied) |
| 49-59 | Columns not used, with reasons | mapping.json `excluded_leakage`, `excluded_post_booking` | OK (copied) |
| 61-71 | Row filters 500 -> 499, one row with 0 guests | clean_log.json `steps` | OK (copied; recomputed identically) |
| 73-80 | Other columns in your data (6) | mapping.json `unmapped` | OK |
| 84 | 37.3%, 186 of 499, CI, 67,891 (assumed EUR) | overall.json | OK |
| 86 | Decision rule; 43 tested: 0 / 1 / 3 / 39 | config.json `flag_threshold_pp`, `min_n`; overall.json counts; contract section 6 | OK |
| 90 | No segment flagged high-risk | overall.json `segments_high_risk` = 0 | OK |
| 92 | Adjusted check: logistic regression, HC1 errors, associational | adjusted.csv (no SE type recorded) | unclear (C4) |
| 94 | Only segments covering most of the file can be judged, "by construction close" to overall | segments.csv; arithmetic: a segment with share f can differ from overall by at most (1-f), i.e. at most 19.8 pp at n >= 400 | OK |
| 94 | 181-365: 58.6% on 99; no requests 49.0% on 296; 1 previous cancellation 93.3% on 30; "I am not sure" | segments.csv | OK |
| 96 | Figure "Flagged segments" | fig_segments.png (shows only the low-risk No Deposit bar) | unclear (C4) |
| 102 | No Deposit: 430, 27.2%, 23.2%-31.6%, -10.1 pp, 52,197, 0.0%, not estimable, not flagged | segments.csv row `deposit_type,No Deposit`; adjusted.csv `converged=False`; dedup_comparison.csv | OK |
| 104 | -10.1 pp just past threshold; model did not converge; 2 duplicate rows | segments.csv `diff_pp`; adjusted.csv; overall.json `duplicate_rows` | OK |
| 104 | "Its comparison group is the 69 bookings with another deposit type" | Decision rule (line 86) compares with the overall rate, not the other 69 | unclear (C3) |
| 108 | Too small to judge: 39 segments with n | segments.csv `verdict = too small to judge` | OK (all 39 checked) |
| 112 | Theory text and verdict rule; H3a/H3b one idea | (rule stated in report) | OK |
| 114-123 | Hypotheses table | hypotheses.csv | OK (copied) |
| 125 | Theory verdict inconclusive | overall.json `theory_verdict`; follows the rule in line 112 (no fail, no support) | OK |
| 127 | H1 58.6%, 71.4% vs 37.3%; H2 20.6%, 19.4%; H3a 2+ single booking | hypotheses.csv | OK |
| 131-135 | Deposit trap table | deposit_composition.csv (customer-type columns omitted) | OK (copied) |
| 137 | 27.2% vs 100.0% for 68 Non Refund; median 201 vs 66; 95.6% TA/TO; no Online TA; 54.9% Online TA | deposit_composition.csv | OK |
| 137 | "Long lead time and tour-operator channels are themselves associated with cancelling" | segments.csv: lead_time 181-365 (n=99) and TA/TO (n=399) are both "too small to judge" | overstated (C1) |
| 137 | Fair test: random deposit terms within channel and lead-time band | (action) | OK |
| 141 | 2 (0.4%) exact copies of an earlier row | overall.json `duplicate_rows`, `duplicate_share` | OK |
| 143-152 | Main vs dedup table | overall.json, overall_dedup.json | OK (copied) |
| 154-158 | 1 of 43 verdicts change; No Deposit 27.2% / 27.2% | dedup_comparison.csv `verdict_changed` | OK |
| 160 | Both duplicates are cancelled bookings in deposit Other (69 -> 67); gap moves under 10 pp; what holds either way | segments.csv vs segments_dedup.csv (`deposit_type,Other` 69/69 -> 67/67; No Deposit diff -9.81 pp); overall 186 -> 184 | OK |
| 164 | Links, not causes; alternative explanation for No Deposit flag | deposit_composition.csv | OK |
| 168-171 | Limits: associational, multiple comparisons (43), duplicates, revenue ignores resold rooms | overall.json `segments_tested` | OK |
| 172 | Excluded columns "left out to avoid using information recorded after the outcome" | mapping.json: post-booking columns are excluded because they can change after booking; country and parking as a precaution | unclear (C6) |
| 176 | No firm finding; 499 rows; 39 of 43 too small | overall.json | OK |
| 178 | Action 1: 181-365, 58.6% on 99, too small; random half, control, measures | segments.csv | OK numbers; not tied to a flagged segment (C2) |
| 179 | Action 2: deposit terms; 68 Non Refund all cancelled | deposit_composition.csv | OK |
| 180 | Action 3: 49.0% on 296 vs 20.6% and 19.4%, too small | segments.csv | OK numbers; not tied to a flagged segment (C2) |
| 192 | validation passed, 0 errors, 1 warning (currency) | validation.json | OK |
| 193 | Source unchanged, SHA-256 dcfd726b2575... | source_check.json | OK |
| 194 | `report_check.json`: "see below once report_check.py has run" | no such file in the run folder, and nothing below refers to it | unclear (C5) |

No-show coding (assumptions.md item 1) is not mentioned anywhere in the report: see C7.

## Part 2: recomputation

`critic_recompute.py` reads only the 19 mapped columns, codes `is_canceled` in {1} as cancelled, applies the six filters in its own code, bins as in `config.json` (right-closed: 0-7, 8-30, ..., >365; 0-50, 51-100, ...; 0-2, 3-4, 5-7, >7), pools categorical levels under 100 into "Other", and uses the Wilson 95% interval.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows loaded | 500 | 500 | 0 | 65 |
| Rows removed (party size 0) | 1 | 1 | 0 | 68 |
| Rows removed (all other filters) | 0 each | 0 each | 0 | 66-71 |
| Rows analysed | 499 | 499 | 0 | 21, 84 |
| Cancellations | 186 | 186 | 0 | 13, 84 |
| Overall rate | 37.3% | 37.27% | < 0.1 pp | 13, 84 |
| Overall 95% CI | 33.1% to 41.6% | 33.14% to 41.60% | < 0.1 pp | 13, 84 |
| Revenue on cancelled bookings | 67,891 | 67,890.98 | 0 | 13, 84 |
| Segments tested / high / low / not flagged / too small | 43 / 0 / 1 / 3 / 39 | 43 / 0 / 1 / 3 / 39 | 0 | 86 |
| Low-risk: deposit_type = No Deposit, bookings | 430 | 430 | 0 | 102 |
| Low-risk: deposit_type = No Deposit, rate | 27.2% | 27.21% | < 0.1 pp | 102 |
| Low-risk: No Deposit, 95% CI | 23.2% to 31.6% | 23.22% to 31.60% | < 0.1 pp | 102 |
| Low-risk: No Deposit, vs overall | -10.1 pp | -10.07 pp | < 0.1 pp | 102, 104 |
| Low-risk: No Deposit, revenue at risk | 52,197 | 52,197.43 | 0 | 102 |
| deposit_type = Other (all cancelled) | 69, 100.0% | 69, 100.0% | 0 | 16, 104 |
| Non Refund / Refundable split; median lead time | 68 / 1; 201 vs 66 days | 68 / 1; 201 vs 66 days | 0 | 16, 137 |
| lead_time 181-365 | 99, 58.6% | 99, 58.59% | 0 | 14, 94, 116, 178 |
| lead_time >365 | 14, 71.4% | 14, 71.43% | 0 | 117, 127 |
| special requests 0 / 1 / 2+ | 296, 49.0% / 131, 20.6% / 72, 19.4% | 296, 48.99% / 131, 20.61% / 72, 19.44% | 0 | 14, 94, 118-119, 180 |
| previous cancellations 1 / 2+ | 30, 93.3% / 1, 0.0% | 30, 93.33% / 1, 0.0% | 0 | 94, 120-121 |
| previous bookings not cancelled 1 / 2+ | 3, 33.3% / 10, 0.0% | 3, 33.33% / 10, 0.0% | 0 | 122-123 |
| All 39 "too small to judge" segment sizes | as in line 108 | identical | 0 | 108 |
| arrival_month levels | all < 100, pooled to one level | largest month 65; one pooled level of 499 | 0 | 25 |

All 43 segments match segments.csv in n, cancellations, rate, CI, diff_pp, revenue and verdict. No differences to flag.

Duplicates: only the mapped columns may be read, so full-row duplicates cannot be reproduced exactly. On the 19 mapped columns, 3 rows duplicate an earlier one. Two full-row duplicates (the report's figure) are consistent with that upper bound.

## Part 3: consistency

- Segment sizes add up to 499 for each of the 14 characteristics analysed (recomputed and checked in segments.csv). arrival_month is correctly left out as a single pooled level.
- Every rate lies inside its own CI (segments.csv, hypotheses.csv). The 0% and 100% rates sit on the CI bound, which is expected.
- Each number is identical wherever it appears: 37.3% / 186 / 499 / 67,891 (lines 13, 84), 37.0% / 497 (lines 13, 146), 27.2% (lines 16, 102, 133, 137, 158), 58.6% on 99 (lines 14, 94, 116, 178), 49.0% on 296 (lines 14, 94, 180), 68 of 69 (lines 16, 104, 137, 179), 0/1/3/39 (lines 86, 147). "Read this first" has not been filled yet, which is expected at this stage.
- Labels follow the rule on line 86. No Deposit: 27.2% <= 37.3% - 10 = 27.3% and CI upper 31.6% < 37.3%, so it is low-risk. The three "not flagged" segments are within 10 pp. Without duplicates: -9.81 pp, so it is not flagged.

## Part 4: sense

- The report answers the question as written. On this file no characteristic is reliably linked to a higher rate, the leads are named, and the first step is a re-run on the full export.
- Conclusions follow from the verdicts. Nothing is called "supported". The theory verdict "inconclusive" follows the rule on line 112, since neither H1 nor H2 fails or is supported.
- Limits are stated: associational (lines 92, 164, 168), multiple comparisons (169), duplicates (141-160, 170) and rebooking (171). The no-show assumption is not stated (C7).
- Actions: every action is a randomised test with a control group and named measures. Actions 1 and 3 are tied to segments that are too small to judge, not to a flagged segment (C2). Action 2 is tied to the only flag and says that flag depends on duplicates.
- The deposit gap is explained by who books, but the supporting sentence overstates what the file shows (C1).

## Part 5: checklist

1. Outcome coding: OK. `positive_values = [1]`, outcome values {0, 1}, rate 37.3% is plausible. No-show inclusion cannot be checked and is not stated in the report: C7.
2. Leakage: OK. No mapped column is recorded at or after arrival or cancellation. Nights are derived from booked weekend and week nights, not from a total-stay column. No segment with at least 400 bookings has a rate of 0% or 100%. deposit_type = Other is 100% on 69 bookings, which is below the threshold. The report raises this rate itself (lines 104, 137) and links it to the non-converging model.
3. Personal data: OK. `dropped_pii` is empty. No values of `agent` or `company` appear in the report.
4. Filters: OK. All six filters are listed with counts and reasons (lines 63-71) and recomputed identically.
5. No claim relies on an excluded column: OK.
6. Causal wording: OK. No "drives", "raises", "lowers" or causal verbs. Associational wording is used throughout.
7. Deposit gap explained by who books, not as a cause: OK. The supporting claim is overstated: C1.
8. Conclusions that change without duplicates are labelled: OK (lines 16, 102, 104, 160, 176, 179).
9. H3a and H3b are not counted as independent evidence: OK (line 112).
10. Money labelled with currency: OK. "in the file's currency (assumed EUR)" appears on lines 13, 84 and the header of 100.
11. "Other columns in your data" lists every unused column: OK. 19 mapped + 5 leakage + 2 post-booking + 6 unmapped = 32, which matches the 32 columns read (clean_log.json, assumptions.md).

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | line 137 | "Long lead time and tour-operator channels are themselves associated with cancelling" is stated as an established finding. Under the report's own rule, neither is shown in this file. | segments.csv: `lead_time_bin,181-365` n=99 and `distribution_channel,TA/TO` n=399 (+5.1 pp) are both "too small to judge". | Say that in this file these groups show higher raw rates (58.6% on 99; 42.4% on 399) but are too small to judge, so this explanation is plausible, not shown. |
| C2 | medium | lines 176-180 | Actions 1 and 3 are not tied to a flagged segment. They rest on segments that are too small to judge. Line 17 makes Action 1 conditional on the re-run confirming the gap, but line 178 and Action 3 do not. | segments.csv: lead_time 181-365 and special_requests 0 have verdict "too small to judge"; the only flag is No Deposit (low-risk). | State on lines 178 and 180 that each test is to be run only if the full-data re-run flags that segment. |
| C3 | low | line 104 | "Its comparison group is the 69 bookings with another deposit type" is misleading. The flag compares the segment with the overall rate (37.3%, which includes the segment itself). Only the adjusted check compares it with the other bookings. | line 86 decision rule; adjusted.csv `raw_diff_vs_rest_pp` = -72.8 | Say "the rest of the file, against which the overall rate is pulled up, is the 69 bookings with another deposit type", or name which comparison is meant. |
| C4 | low | lines 92, 96 | The "High-risk segments" section has a sentence about the adjusted check that applies to no segment there. It also shows a figure titled "Flagged segments" that contains only the low-risk No Deposit bar. "HC1 errors" is not recorded in any run file. | overall.json `segments_high_risk` = 0; fig_segments.png; adjusted.csv has no SE-type column | Move the sentence and the figure to "Low-risk segments" and caption the figure as the low-risk flag. Name the source of the HC1 statement or drop it. |
| C5 | low | line 194 | "`report_check.json`: see below once `report_check.py` has run" points to a file that is not in the run folder and to nothing below. | run folder listing | Replace it with the report_check result once it has run, or remove the line. |
| C6 | low | line 172 | Excluded columns are described as "left out to avoid using information recorded after the outcome". That is accurate only for the leakage columns. booking_changes and days_in_waiting_list are excluded because they can change after booking. country and parking are excluded as a precaution. | mapping.json `excluded_post_booking`, `excluded_leakage` reasons | Say "recorded at or after arrival or cancellation, or able to change after booking". |
| C7 | low | lines 13, 84, 166-172 | The report never says that no-shows are assumed to be coded as cancelled, or that this could not be checked. The assumption is only in assumptions.md item 1. If no-shows are coded 0, the overall rate and every segment rate are understated. | assumptions.md item 1; contract section 2 (`is_canceled` includes no-shows) | Add one Limits bullet: no-shows are assumed to be in `is_canceled = 1`, which was not verified. |
