# Critic review of results/smoke-20261205-2221

Files read: `report.md`, `mapping.json`, `mapping_suggested.json`, `assumptions.md`, `config.json`, `validation.json`, `source_check.json`, `clean_log.json`, `clean_log_dedup.json`, `overall.json`, `overall_dedup.json`, `segments.csv`, `dedup_comparison.csv`, `hypotheses.csv`, `adjusted.csv`, `deposit_composition.csv`, `fig_segments.png`, and `docs/data-contract.md`. Source data read only by `critic_recompute.py`, mapped columns only (19 of 32; `dropped_pii` is empty).

## Part 1: line by line
| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1 | report on `data/derived/variants/smoke.csv` | mapping.json `source_file` | OK |
| 5 | business question | overall.json `business_question` | OK |
| 13 | 37.3%, 186 of 499, CI 33.1% to 41.6%; 37.0% without duplicates | overall.json `overall_rate`, `cancellations`, `rows`, `overall_ci_*`; overall_dedup.json `overall_rate` 0.3702 | OK (recomputed) |
| 14 | no high-risk segment, with or without duplicates; 39 of 44 too small; "lack of evidence" | overall.json `segments_high_risk` 0, `segments_tested` 44, `segments_too_small` 39; overall_dedup.json `segments_high_risk` 0 | OK |
| 15 | theory verdict inconclusive, with and without duplicates | overall.json / overall_dedup.json `theory_verdict` | OK |
| 16 | only flag No Deposit low-risk, 27.2% vs 37.3%; depends on 2 duplicate rows; deposit bookings booked earlier, almost all TA/TO | segments.csv row `deposit_type,No Deposit`; dedup_comparison.csv `verdict_changed=True`; overall.json `duplicate_rows` 2; deposit_composition.csv median lead 192 vs 66, TA/TO 94.2% | OK |
| 17 | first action: larger export, then test leads with a control group | report actions section | OK (see C6) |
| 21 | 499 rows; characteristics found incl. arrival_month; missing none | clean_log.json `rows_final`; mapping.json `fields`, `missing_fields` [] | OK for counts; arrival_month listed as found but could not be analysed (C2) |
| 23-43 | field mapping table | mapping.json `fields` | OK (copied, every row checked) |
| 45-55 | columns not used, with reasons | mapping.json `excluded_leakage`, `excluded_post_booking` | OK (copied, all 7 rows checked) |
| 59-67 | filter table 500 -> 499, 1 removed for 0 guests | clean_log.json `steps` | OK (copied; recomputed) |
| 61 | "read 32 non-personal columns" | mapping_suggested.json `column_types` (32 columns) | OK |
| 71-76 | 6 other columns | mapping.json `unmapped` | OK; 19 mapped + 5 leakage + 2 post-booking + 6 unmapped = 32 |
| 80 | 37.3%, 186 of 499, CI; revenue 67,891 in the file's currency (assumed EUR) | overall.json `revenue_at_risk` 67890.98; mapping.json `currency` null | OK (recomputed as sum of adr x nights over cancelled rows) |
| 82 | decision rule; 44 tested: 0 / 1 / 39 | config.json `flag_threshold_pp` 10, `min_n` 400; overall.json | OK for numbers; one of the 44 is the whole file (C2) |
| 86 | no segment flagged high-risk | overall.json `segments_high_risk` 0 | OK |
| 88 | adjusted check: logistic regression, HC1, associational | adjusted.csv (`n_controls` 13; method not recorded in a file) | OK (method description only) |
| 90 | leads: 181-365 days 58.6% (99), no special requests 49.0% (296), 1 previous cancellation 93.3% (30), deposit Other 100.0% (69) | segments.csv rows `lead_time_bin,181-365`, `special_requests_bin,0`, `previous_cancellations_bin,1`, `deposit_type,Other` | numbers OK; "the largest gaps" omits lead time >365 (+34.2 pp) (C4) |
| 92 | figure | fig_segments.png (No Deposit bar 27.2%, CI, dashed overall line) | OK |
| 98 | No Deposit: 430, 27.2%, 23.2%-31.6%, -10.1 pp, 52,197, 0.0% dup, AME -67.1 pp [+nan, +nan], "holds: no (CI includes 0)", not flagged without dups | segments.csv; adjusted.csv `ame_pp` -67.14, CI empty, `converged` False, `holds_when_adjusted`; dedup_comparison.csv | numbers OK; "CI includes 0" is not true when there is no CI (C3) |
| 100 | flag just passes (-10.1 vs 10); disappears without dups; adjusted check did not converge; 69 of 69 cancelled; "No Deposit is low-risk mainly because it is compared with a group that cancelled every time" | segments.csv; dedup_comparison.csv; adjusted.csv `converged` False; segments.csv `deposit_type,Other` 69/69 | OK except last sentence: the rule compares with the overall rate, not with the deposit group (C5) |
| 104 | 39 too-small segments with n | segments.csv (all 39 `too small to judge` rows) | OK (count and every n checked) |
| 108 | theory and decision rule for H1/H2; H3a/H3b one idea | report text | OK |
| 110-119 | hypotheses table | hypotheses.csv (8 rows) | OK (copied, every row checked) |
| 121 | theory verdict inconclusive | overall.json `theory_verdict`; rule on line 108 (H1, H2 both too small -> inconclusive) | OK |
| 123 | every bin < 400; raw rates point the theory's way; H3a 2+ has one booking | hypotheses.csv (n 99, 14, 131, 72 vs 37.3%; H3a 2+ n=1) | OK, hedged ("I am not sure") |
| 127-130 | deposit table | deposit_composition.csv (top_customer_type columns omitted) | OK (copied; median lead time and shares recomputed) |
| 132 | Other pools Non Refund and Refundable (each < 100); "not evidence that asking for a deposit is linked to more cancellations" | critic_recompute.json `raw_level_counts_before_pooling` (Non Refund 68, Refundable 1) | pooling OK; "not ... linked" contradicts the table, which does show a link (C1) |
| 134 | median 192 vs 66 days; 58.6% for 181-365 days | deposit_composition.csv; segments.csv | OK |
| 135 | none via Online TA; 94.2% vs 77.7% TA/TO | deposit_composition.csv; critic_recompute.json `deposit_market_segment_share` (Online TA 0.0) | OK |
| 136 | all duplicate rows in the deposit group (2.9% vs 0.0%); hints at group bookings | deposit_composition.csv `duplicate_share` (0.029 x 69 = 2 = overall.json `duplicate_rows`) | OK, hedged |
| 138 | 100% unusual; check a sample; adjusted check did not converge; randomised test | adjusted.csv `converged` False | OK |
| 142 | 2 of 499 (0.4%) exact copies | overall.json `duplicate_rows` 2, `duplicate_share` 0.004; clean_log_dedup.json | OK |
| 144-153 | main vs without duplicates table | overall.json, overall_dedup.json (rows 497, rate 37.0%, 0/0/39, hypotheses, theory) | OK (copied, every row checked) |
| 155-159 | 1 of 44 verdicts change: No Deposit 27.2% both ways | dedup_comparison.csv (one `verdict_changed=True`) | OK |
| 161 | both dups are cancelled deposit bookings; overall 37.3% -> 37.0%; gap falls inside 10 pp | dedup_comparison.csv `deposit_type,Other` 69 -> 67 at 100%; overall.json 186 -> overall_dedup.json 184; 27.21 - 37.02 = -9.8 pp | OK (arithmetic, not causal) |
| 163 | holds either way: overall rate, no high-risk, 39 too small, hypotheses, theory | overall.json vs overall_dedup.json | OK |
| 167 | links not causes; alternative explanation for the deposit gap | deposit_composition.csv | OK |
| 171-175 | limits: associational, multiple comparisons (44), duplicates, revenue ignores resale, excluded columns | overall.json `segments_tested` | OK |
| 179 | no high-risk; only flag depends on duplicates; tests not policy | overall.json; dedup_comparison.csv | OK |
| 181 | action 1: re-run on a larger export | report | not a test with a control group (C6) |
| 182 | action 2: check 69 deposit bookings; randomised deposit-term test with control and measures | segments.csv `deposit_type,Other` n 69 | OK |
| 183 | action 3: reconfirmation test; leads 58.6% and 49.0%, both too small | segments.csv | numbers OK; tied to unflagged segments and the special-requests lead is not what the test targets (C6) |
| 187-191 | critic review section (placeholder) | - | not yet filled (expected at this stage) |
| 195 | validation passed with one currency warning | validation.json `passed` true, 1 warning | OK |
| 196 | source file unchanged | source_check.json `unchanged` true | OK |
| 197 | report_check.json see Read this first | - | pending (expected) |

## Part 2: recomputation
`critic_recompute.py` reads `mapping.json`, the 19 mapped columns of the source file, codes `is_canceled` in [1] as cancelled, applies the six row filters by reason, bins with `config.json` edges (right-closed, labelled as in the report), pools categorical levels below 100 into "Other", and computes Wilson 95% CIs. Output: `critic_recompute.json`.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows loaded | 500 | 500 | 0 | 64 |
| Rows removed: 0 guests | 1 | 1 | 0 | 64 |
| Rows removed: all other filters | 0 | 0 | 0 | 62-67 |
| Rows analysed | 499 | 499 | 0 | 13, 21, 80 |
| Cancellations | 186 | 186 | 0 | 13, 80 |
| Overall rate | 37.3% | 37.27% | 0.00 pp | 13, 80 |
| Overall 95% CI | 33.1% to 41.6% | 33.14% to 41.60% | 0.00 pp | 13, 80 |
| Revenue at risk (adr x nights, cancelled) | 67,891 | 67,890.98 | 0 | 80 |
| Low-risk: deposit_type = No Deposit, bookings | 430 | 430 | 0 | 98 |
| Low-risk: deposit_type = No Deposit, rate | 27.2% | 27.21% | 0.00 pp | 16, 98 |
| Low-risk: No Deposit, CI | 23.2% to 31.6% | 23.22% to 31.60% | 0.00 pp | 98 |
| Low-risk: No Deposit, vs overall | -10.1 pp | -10.07 pp | 0.00 pp | 98, 100 |
| Low-risk: No Deposit, revenue at risk | 52,197 | 52,197.43 | 0 | 98 |
| High-risk segments | 0 | 0 | 0 | 14, 82, 86 |
| Verdict counts (high / low / too small / not flagged) | 0 / 1 / 39 / (4) | 0 / 1 / 39 / 4 | 0 | 82 |
| Lead time 181-365: n, rate | 99, 58.6% | 99, 58.59% | 0 | 90, 112, 183 |
| No special requests: n, rate | 296, 49.0% | 296, 48.99% | 0 | 90, 183 |
| 1 previous cancellation: n, rate | 30, 93.3% | 30, 93.33% | 0 | 90, 116 |
| Deposit Other: n, rate | 69, 100.0% | 69, 100.0% | 0 | 90, 130 |
| Deposit Other pools | Non Refund, Refundable | Non Refund 68, Refundable 1 | - | 132 |
| Median lead time, No Deposit / deposit | 66 / 192 | 66 / 192 | 0 | 129-130, 134 |
| All 44 segments in segments.csv (n, rate, verdict) | - | identical | none | 98, 104 |
| Without duplicates (on mapped columns only) | 497 rows, 37.0%; No Deposit not flagged | 496 rows, 37.10%; No Deposit -9.8 pp, not flagged | 1 row (expected: I can only see 19 of 32 columns, so one more row looks duplicated) | 146-148 |

No count differs and no rate differs by more than 0.1 pp.

## Part 3: consistency
- Segment sizes add up to 499 for every characteristic (hotel 323+176; lead time 78+66+133+109+99+14; adr 52+234+147+47+19; nights 198+187+91+23; party 100+335+45+19; deposit 430+69; market segment 236+263; channel 399+100; customer type 373+105+21; repeated 482+17; previous cancellations 468+30+1; previous bookings 486+3+10; meal 387+112; special requests 296+131+72; arrival month 499). OK.
- Every rate in segments.csv and hypotheses.csv lies inside its own CI (checked in the script). OK.
- Each number is the same wherever it appears (37.3% / 186 / 499 / 37.0% / 27.2% / 58.6% / 49.0% / 69 / 44 / 39). OK. "Read this first" is not filled yet.
- Labels follow the rule on line 82: No Deposit has diff -10.07 pp and CI upper 31.6% < 37.3%, so low-risk; no segment with n >= 400 meets the high-risk rule. OK. The `adjusted.csv` "holds" column is not consistent with its own empty CI (C3).

## Part 4: sense
- The report answers the question as written: no characteristic can be shown to have a high rate in this 499-row file, and it says why. OK.
- Conclusions follow the verdicts; the theory verdict follows the rule on line 108. OK.
- Limits stated: associational (171), multiple comparisons (172), duplicates (173, robustness section), rebooking (174). OK.
- Actions: action 2 is tied to the only flag and is a randomised test with a control and measures. Action 1 is a data step, not a test, and action 3 rests on too-small leads; the report says so openly (C6).
- One sentence reverses the meaning of the deposit table (C1). Arrival month was in effect not analysed and this is not said (C2).

## Part 5: checklist
1. Outcome coding: OK. `positive_values` [1], two values only, 37.3% is plausible. No-shows: I cannot check this without reading the excluded `reservation_status`; assumptions.md item 2 and the contract say 1 includes no-shows.
2. Leakage: OK. No segment with n >= 400 at 0% or 100%. `deposit_type = Other` is 100% but n = 69; the report flags it as unusual and asks for a check (line 138). Nights come from weekend + week nights, not a total-stay column.
3. Personal data: OK (`dropped_pii` empty; no personal values in the report).
4. Filters: OK (every step counted with a reason; recomputed).
5. No claim relies on an excluded column: OK.
6. Causal wording: OK, no causal verbs about bookings. Line 132 has a wording problem in the other direction (C1).
7. Deposit gap explained by who books: OK (lines 132-138, 167).
8. Duplicate dependence labelled: OK (lines 16, 98, 100, 161).
9. H3a / H3b not counted twice: OK (line 108).
10. Money labelled: OK (lines 80, 96).
11. Other columns list every unused column: OK (6 of 6).

## Issues
| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | line 132 | "That is not evidence that asking for a deposit is linked to more cancellations" contradicts the table just above it: deposit bookings cancelled 100% vs 27.2%, which *is* a link. What the table cannot show is that the deposit causes the difference. | deposit_composition.csv: Other 69 at 1.0, No Deposit 430 at 0.272 | Reword to "That is not evidence that asking for a deposit leads to more cancellations, or that dropping deposits would help, ...". |
| C2 | medium | lines 21, 82, 172 | Arrival month could not be analysed: all 12 months have fewer than 100 bookings (largest August 65), so all were pooled into one "Other" level that is the whole file. The report lists arrival_month as a characteristic found and counts this segment among the "44 segments tested", without saying seasonality was not checked. | segments.csv row `arrival_month,Other,499,...,diff_pp 0.0`; critic_recompute.json `raw_level_counts_before_pooling.arrival_month` | Say under Data used that arrival month was not analysable in this file (every month < 100 bookings), and note that one of the 44 "segments" is the whole file. |
| C3 | low | line 98 | Adjusted-check cell reads "-67.1 pp [+nan, +nan]; holds: no (CI includes 0)". There is no CI, so "CI includes 0" is not the reason; the model did not converge. The cell also shows an estimate that line 100 says must not be used. | adjusted.csv: `ame_ci_low_pp`, `ame_ci_high_pp` empty, `converged` False | Show "not estimable (model did not converge)" in the cell instead of the AME and the CI reason. |
| C4 | low | line 90 | "the largest gaps above the overall rate are ..." leaves out lead time >365 days (71.4%, +34.2 pp, 14 bookings), which is larger than two of the listed gaps (181-365 +21.3 pp, no special requests +11.7 pp), while 1 previous cancellation (30 bookings) is included. | segments.csv rows `lead_time_bin,>365`, `lead_time_bin,181-365`, `special_requests_bin,0` | List the gaps in order, including >365, or state the selection rule (for example a minimum size). |
| C5 | low | line 100 | "'No Deposit' is low-risk here mainly because it is compared with a group that cancelled every time" misdescribes the rule: the segment is compared with the overall rate (37.3%), not with the deposit group. The overall rate is pulled up by the 69 deposit bookings at 100%. | report line 82 (rule); segments.csv `diff_pp` -10.07 vs overall | Reword: "... mainly because the overall rate it is compared with includes 69 deposit bookings that all cancelled." |
| C6 | low | lines 17, 181, 183 | Action 1 (re-run on a larger export) is a prerequisite, not a test with a control group and a measure. Action 3 rests on segments that are too small to judge, not on a flag, and cites the no-special-requests lead (49.0%) although the test only targets bookings made more than 180 days ahead. The report is open that these are leads. | segments.csv: `lead_time_bin,181-365` and `special_requests_bin,0` are "too small to judge" | Present action 1 as a prerequisite rather than an action; in action 3, drop the special-requests citation or add it to the eligibility rule. |
