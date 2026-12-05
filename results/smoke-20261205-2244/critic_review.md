# Critic review of results/smoke-20261205-2244

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1 | Report on `data/derived/variants/smoke.csv` | mapping.json `source_file` | OK |
| 5 | Business question | overall.json `business_question` | OK |
| 9 | ANALYST placeholder ("Read this first") | not filled yet | expected at this stage, no issue |
| 13 | 37.3%, 186 of 499, CI 33.1% to 41.6% | overall.json `overall_rate`, `cancellations`, `rows`, `overall_ci_*` | OK; but see C1 (no-show coding not stated) |
| 13 | 67,891 in the file's currency (assumed EUR) | overall.json `revenue_at_risk` = 67890.98; mapping.json `currency` = null | OK |
| 13 | without the 2 duplicates 37.0%, holds either way | overall_dedup.json `overall_rate` = 0.3702; overall.json `duplicate_rows` = 2 | OK |
| 14 | none of 43 high-risk; 39 of 43 under 400; holds with and without duplicates | overall.json `segments_*`; overall_dedup.json | OK |
| 15 | inconclusive; 181-365: 58.6%, >365: 71.4%, 1 request 20.6%, 2+ 19.4%; all too small | hypotheses.csv rows H1, H2 | OK |
| 16 | 69 deposit bookings, Non Refund and Refundable pooled as Other, 100.0% vs 27.2% | segments.csv deposit_type rows; mapping_suggested.json `distinct_values.deposit_type` | OK; see C7 (68 of the 69 are Non Refund) |
| 16 | median lead 192 vs 66, none from Online TA, not evidence deposits cause cancellations | deposit_composition.csv (`top_market_segment` Other = 100%) | OK |
| 17 | only flag (No Deposit low-risk) disappears without the 2 duplicates | dedup_comparison.csv row deposit_type = No Deposit | OK |
| 21 | 499 rows; characteristics found; "Missing from this file: nights" | clean_log.json `rows_final`; mapping.json `fields`, `missing_fields` | OK, but see C2 (nights is analysed as nights_bin) |
| 25 | arrival_month not analysable, every level < 100 | overall.json `characteristics_not_analysable` | OK |
| 27-47 | field mapping table | mapping.json `fields` | OK (copied, all 19 rows checked) |
| 49-59 | columns not used and reasons | mapping.json `excluded_leakage`, `excluded_post_booking` | OK (copied, all 7 rows checked) |
| 61-71 | row filter table: 500 -> 499, 1 row with 0 guests | clean_log.json `steps` | OK (recomputed, see Part 2) |
| 73-80 | other columns in your data (6) | mapping.json `unmapped` | OK; 19 mapped + 7 excluded + 6 listed = 32 columns (mapping_suggested.json `column_types`) |
| 84 | 37.3%, 186 of 499, CI, 67,891 (assumed EUR) | overall.json | OK; see C1 |
| 86 | decision rule; 43 tested: 0 high, 1 low, 39 too small | config.json; docs/data-contract.md section 6; overall.json | OK; see C3 (3 "not flagged" segments not mentioned) |
| 90 | no segment flagged high-risk | segments.csv `verdict` | OK |
| 92 | adjusted check holds every other characteristic equal; associational | adjusted.csv (`converged` = False) | unclear, see C4 |
| 94 | 39 of 43 too small; none of the rest 10 pp above 37.3%; 93.3% of 30; 100.0% of 69 | segments.csv | OK |
| 96 | figure | fig_segments.png (No Deposit bar, 27.2% with CI, dashed line at overall) | OK |
| 100-102 | No Deposit: 430, 27.2%, 23.2% to 31.6%, -10.1 pp, 52,197, 0.0%, not estimable, not flagged without duplicates | segments.csv row 2; adjusted.csv; dedup_comparison.csv | OK |
| 106 | 39 too-small segments with n | segments.csv `verdict` = too small to judge | OK (all 39 checked by script) |
| 110 | theory rule; H3a/H3b one idea, not independent | report's own rule | OK |
| 112-121 | hypothesis table | hypotheses.csv (all 8 rows) | OK (copied, checked) |
| 123 | theory verdict inconclusive | overall.json `theory_verdict`; rule on line 110 (neither H1 nor H2 fails, neither supported) | OK |
| 125 | every bin < 400; raw rates point the expected way; 14 to 131 bookings; H3 bins 1 to 30; 2+ has one booking | hypotheses.csv | OK |
| 129-132 | deposit composition table | deposit_composition.csv | OK (copied, checked) |
| 134 | every one of 69 cancelled vs 27.2% | segments.csv | OK |
| 134 | "does not mean asking for a deposit is associated with cancellation for the same guest" | n/a | unclear, see C5 |
| 134 | median 192 vs 66; none through Online TA; 100.0% in pooled Other; 94.2% via TA/TO | deposit_composition.csv | OK |
| 134 | "such as groups and offline tour operators"; "blocks that are released in bulk" | not in any run file | not in the files, see C6 |
| 134 | model did not converge, likely because every deposit booking cancelled; randomised test proposed | adjusted.csv `converged` = False | OK |
| 138 | 2 of 499 (0.4%) exact copies; no booking ID | overall.json `duplicate_rows`, `duplicate_share`; clean_log_dedup.json | OK |
| 140-149 | robustness table: 499/497, 37.3%/37.0%, 0/1/39 vs 0/0/39, H results, theory verdict | overall.json; overall_dedup.json; hypotheses_dedup.csv | OK (copied, checked) |
| 151-155 | 1 of 43 verdicts changes; No Deposit 27.2% both | dedup_comparison.csv (43 rows, 1 `verdict_changed` = True) | OK |
| 157 | gap moves just under 10 pp; -10.1 pp in main run | segments.csv `diff_pp` = -10.07; 27.21 - 37.02 = -9.81 pp | OK |
| 159 | holds either way: rate, no high-risk, H too small, inconclusive | overall.json; overall_dedup.json | OK |
| 163 | links not causes; deposit gap "most likely explained by who books each type ... not by the deposit itself"; "online-agency guests mostly do not" | deposit_composition.csv; adjusted.csv | overstated, see C8 |
| 163 | no arrival month has 100 bookings | overall.json `characteristics_not_analysable` | OK |
| 167 | adjusted check holds other recorded characteristics equal | adjusted.csv (did not converge) | unclear, see C4 |
| 168-171 | multiple comparisons (43 segments), duplicates, rebooking, excluded columns | overall.json `segments_tested` | OK |
| 175 | no high-risk flag; low-risk flag depends on duplicates | overall.json; dedup_comparison.csv | OK |
| 177 | Action 1: re-run on full history | n/a | not a test with control and measure, see C9 |
| 178 | Action 2: long-lead reconfirmation, 58.6% of 99, too small; randomised split, control, measures | hypotheses.csv H1 181-365 | OK as a test; tied to a lead, not a flag, see C9 |
| 179 | Action 3: randomised deposit terms within same kind of booking; "associated with fewer cancellations" | n/a | test design OK; wording see C5 |
| 185-187 | critic review section with ANALYST placeholder | not filled yet | expected at this stage, no issue |
| 191 | validation passed, one warning on currency | validation.json | OK |
| 192 | source unchanged, SHA-256 `dcfd726b2575...` | source_check.json `sha256_before`, `unchanged` = true | OK |
| 193 | "see the result recorded after the final check below" | no report_check result below; not in the files yet | not in the files, see C10 |
| 197 | see assumptions.md | assumptions.md | OK |

## Part 2: recomputation

`critic_recompute.py` reads `mapping.json`, loads only the 19 mapped columns (`dropped_pii` is empty), codes `is_canceled` in `[1]` as cancelled, applies the six filters by reason, bins as in `config.json` (right-closed: 0-7, 8-30, ...; adr 0-50, 51-100, ...; nights 0-2, 3-4, 5-7, >7), pools categorical levels under 100 into "Other" (the yes/no `is_repeated_guest` flag is not pooled, matching the report), and uses Wilson 95% CIs. Output: `critic_recompute.json`.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows loaded | 500 | 500 | 0 | 65 |
| Removed: outcome missing / party missing / party 0 / adr invalid / adr > 5000 / lead time invalid | 0 / 0 / 1 / 0 / 0 / 0 | 0 / 0 / 1 / 0 / 0 / 0 | 0 | 66-71 |
| Rows analysed | 499 | 499 | 0 | 13, 21, 84 |
| Cancellations | 186 | 186 | 0 | 13, 84 |
| Overall rate | 37.3% | 37.27% | 0.00 pp | 13, 84 |
| Overall 95% CI | 33.1% to 41.6% | 33.14% to 41.60% | 0.00 pp | 13, 84 |
| Revenue at risk (assumed EUR) | 67,891 | 67,890.98 | 0 | 13, 84 |
| Segments tested | 43 | 43 | 0 | 86 |
| High / low / too small / not flagged | 0 / 1 / 39 / (3) | 0 / 1 / 39 / 3 | 0 | 86 |
| No Deposit (low-risk): bookings | 430 | 430 | 0 | 102 |
| No Deposit: rate | 27.2% | 27.21% | 0.00 pp | 102 |
| No Deposit: CI | 23.2% to 31.6% | 23.22% to 31.60% | 0.00 pp | 102 |
| No Deposit: vs overall | -10.1 pp | -10.07 pp | 0.00 pp | 102, 157 |
| No Deposit: revenue at risk | 52,197 | 52,197.43 | 0 | 102 |
| Deposit Other: bookings / rate | 69 / 100.0% | 69 / 100.0% | 0 | 16, 94, 132 |
| Median lead time, Other vs No Deposit | 192 vs 66 | 192 vs 66 | 0 | 16, 132 |
| All 43 segments in segments.csv (n, rate, verdict) | segments.csv | identical | 0 differences | 102, 106, 114-121 |
| Too-small list on line 106 (39 segments, n each) | 39 | 39, same n | 0 | 106 |
| Leakage suspects (0% or 100% with n >= 400) | none stated | none | 0 | - |
| Without duplicates: rows / rate | 497 / 37.0% | 496 / 37.1% (mapped columns only) | not comparable | 143 |
| Without duplicates: No Deposit verdict | not flagged | not flagged (-9.8 pp) | same conclusion | 155, 157 |

Note on the last two rows: the pipeline defines duplicates over all 32 columns; the critic may read only the 19 mapped columns, which finds 3 duplicates instead of 2. This is a difference in definition, not an error. Both definitions agree that the No Deposit flag disappears without duplicates.

Additional recomputed facts (not in any run file): the deposit "Other" level is 68 Non Refund and 1 Refundable; its raw market segments are Groups 44, Offline TA/TO 24, Corporate 1; none of the 236 Online TA bookings has a deposit.

No count differs and no rate differs by more than 0.1 pp.

## Part 3: consistency

- Segment sizes: all 14 characteristics add up to 499 (recomputed and in segments.csv). OK.
- Every rate lies inside its Wilson CI in segments.csv and hypotheses.csv (0% and 100% rates sit on the CI bound). OK.
- Same number everywhere: 37.3%, 186 of 499, 67,891, 27.2%, -10.1 pp, 69 / 100.0%, 192 vs 66, 58.6% of 99, 93.3% of 30 and 37.0% are identical across the summary, tables and text. OK.
- Labels follow the rule on line 86: No Deposit (n = 430, -10.07 pp, CI upper 31.6% < 37.3%) is low-risk; the other three segments with n >= 400 (is_repeated_guest = No +0.9 pp, previous_bookings_not_canceled_bin = 0 +0.8 pp, previous_cancellations_bin = 0 -3.5 pp) are correctly not flagged; all others have n < 400. OK.
- `report_check.py` finds 0 untraceable numbers and 0 causal phrases; it fails only on the unfilled ANALYST placeholders and the missing critic_review.md (expected at this stage).

## Part 4: sense

- The business question is answered: no characteristic can be judged high-risk in this file, and the report says why (size) and what to do (get more data, run tests). OK.
- Conclusions follow the verdicts: no hypothesis is called supported; the theory verdict "inconclusive" follows the stated rule. OK.
- Limits: associational, multiple comparisons, duplicates and rebooking are all stated (lines 167-171). OK. The no-show assumption is missing from the report (C1).
- Actions: Action 3 is a randomised test with a control and measures, tied to the deposit gap. Action 2 is a proper test but is tied to a lead, not a flag (labelled as such). Action 1 is not a test (C9).
- Causal reasoning: the report avoids saying deposits cause cancellations, but on line 163 it states the opposite causal conclusion ("not by the deposit itself") more firmly than the data allow (C8), and the replacement of "causes" by "is associated with" on lines 134 and 179 makes those sentences say something false or confusing (C5).

## Part 5: checklist

1. Outcome coding: `positive_values = [1]`, rate 37.3% plausible; whether no-shows are coded 1 is unverified and not stated in the report: C1.
2. Leakage: no segment with 0% or 100% and n >= 400; no total-stay column used (nights = weekend + week nights). OK. (The 100% deposit "Other" group has n = 69 and the report already asks for a coding check; see C7.)
3. Personal data: `dropped_pii` is empty, no personal-data column names; no values from `agent` or `company` appear. OK.
4. Filters: every dropped row is counted with a reason (1 row, 0 guests). OK.
5. No claim relies on an excluded column. OK.
6. Causal wording: no "drives", "raises", "lowers"; overstated non-causal conclusion on line 163: C8; muddled wording: C5.
7. Deposit gap explained by who books each type, not as a cause: OK in substance (lines 16, 134), but overstated on line 163: C8.
8. Conclusions that change without duplicates are labelled (line 157). OK.
9. H3a and H3b explicitly not counted as independent (line 110). OK.
10. Money labelled "in the file's currency (assumed EUR)" on lines 13, 84, 102. OK.
11. "Other columns in your data" lists all 6 unused columns (32 = 19 mapped + 7 excluded + 6). OK.

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | lines 13, 84 (and Limits, 165-171) | The report never says whether no-shows are counted as cancelled. The file has a No-Show status, and assumptions.md item 2 says the analyst is "not sure whether no-shows are coded 1". | mapping_suggested.json `distinct_values.reservation_status` includes "No-Show"; assumptions.md item 2 | Add a limit (and a note next to the overall rate) saying that `is_canceled = 1` is assumed to include no-shows, and this could not be checked. |
| C2 | low | line 21 | "Missing from this file: nights" reads as if stay length was not analysed, but nights_bin is one of the 14 characteristics. | assumptions.md item 4; segments.csv rows `nights_bin` | Say "no total-nights column; nights derived from weekend + week nights". |
| C3 | low | line 86 | "43 segments tested: 0 high-risk, 1 low-risk, 39 too small to judge" leaves out the 3 segments judged "not flagged", so the counts do not add up to 43. | segments.csv: is_repeated_guest = No, previous_bookings_not_canceled_bin = 0, previous_cancellations_bin = 0 are "not flagged" | Add "3 not flagged". |
| C4 | low | lines 92, 167 | The text says the adjusted check "holds every other characteristic equal", but in this run the only adjusted check did not converge and produced no estimate, so nothing was held equal. | adjusted.csv `converged` = False, `status` "not estimable" | Say that the adjusted check could not be estimated in this run. |
| C5 | medium | lines 134, 179 | "That does not mean asking for a deposit is associated with cancellation for the same guest" is wrong as written: the data do show an association (100.0% vs 27.2%). What the data cannot show is an effect of deposit terms. Line 179 repeats the confusion ("can tell whether deposit terms are associated with fewer cancellations"), but a randomised test measures an effect, not an association. | segments.csv deposit_type rows | Rephrase to e.g. "That does not show that asking for a deposit would change whether the same guest cancels" and "can tell whether deposit terms change cancellation rates for the same kind of guest". |
| C6 | low | line 134 | "such as groups and offline tour operators" and "blocks that are released in bulk" describe the pooled "Other" market segment and a mechanism that no run file shows. The first part is correct by the critic's recomputation (Groups 44, Offline TA/TO 24, Corporate 1); the second has no data behind it. | deposit_composition.csv shows only "Other" = 100%; critic_recompute.json `deposit_composition.Other.raw_market_segment` | Add the raw market-segment breakdown of deposit bookings to a results file and cite it, or drop the examples; mark the block-release idea as a guess. |
| C7 | low | lines 16, 134 | "pools Non Refund and Refundable" hides that 68 of the 69 deposit bookings are Non Refund. That 100% of non-refundable bookings cancelled makes the coding check the report already asks for more pressing. | critic_recompute.json `deposit_composition.Other.raw_deposit_types` = Non Refund 68, Refundable 1 | State "68 Non Refund, 1 Refundable" (from a results file), and make the coding check part of the first action. |
| C8 | medium | line 163 | "most likely explained by who books each type ... not by the deposit itself" goes beyond the evidence: the groups differ in composition, but the adjusted check failed, so a deposit effect can be neither shown nor ruled out. "long-lead bookings from travel agents, tour operators and groups take deposits; online-agency guests mostly do not" is also inaccurate: in this file no Online TA booking has a deposit, and most TA/TO bookings (77.7% of No Deposit) have none. | adjusted.csv `converged` = False; deposit_composition.csv (No Deposit TA/TO 77.7%; Other market segment 100%) | Write "may be explained largely by who books each type; this file cannot separate the two", and "no online-agency booking had a deposit". |
| C9 | low | lines 177-178 | Action 1 (re-run on more data) is not a test with a control group and a measure. Action 2 is tied to an unflagged lead (labelled as such). | segments.csv: no high-risk segment; H1 bins too small to judge | Present Action 1 as a precondition, not an action to test; keep the "lead, not a flag" label on Action 2. |
| C10 | low | line 193 | "see the result recorded after the final check below" points to a result that is not in the report or the run files yet. | no report_check outcome in report.md | Record the final report_check result, or reword the line. |
