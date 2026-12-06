# Critic review of results/V1_renamed-20261206-1457

Files read: everything in the run folder (report.md, mapping.json, assumptions.md, config.json, overall.json, overall_dedup.json, clean_log.json, clean_log_dedup.json, segments.csv, segments_dedup.csv, dedup_comparison.csv, hypotheses.csv, hypotheses_dedup.csv, adjusted.csv, flag_composition.csv, flag_overlap.csv, deposit_composition.csv, validation.json, source_check.json) and `docs/data-contract.md`. The source CSV was read only by `critic_recompute.py`, only the 19 columns mapped in `fields` (plus the header row for column names). `dropped_pii` is empty.

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1 | title, source file | mapping.json `source_file` | OK |
| 5 | business question | overall.json `business_question` | OK |
| 9 | "Read this first" placeholder | n/a | not filled yet (expected at this stage; see Part 4) |
| 13 | 36.9% of 19,973 cancelled (7,379); 2,787,121; 30.3% (16,879) without duplicates | overall.json rows/cancellations/overall_rate/revenue_at_risk; overall_dedup.json rows/overall_rate | OK (recomputed) |
| 14 | ranking is by revenue at risk, not riskiness | segments.csv rank_revenue_at_risk | OK |
| 15 | 0 special requests 47.6%, 1,914,062; depends on duplicates | segments.csv row special_requests_bin=0; dedup_comparison.csv (not flagged) | OK |
| 16 | lead 181-365 55.3%, 747,661; holds both ways, adjusted holds | segments.csv; dedup_comparison.csv; adjusted.csv (+8.5 pp, yes) | OK |
| 17 | Non Refund 99.4%, 581,911; holds both ways, adjusted holds | segments.csv; dedup_comparison.csv; adjusted.csv | OK |
| 18 | theory not falsified; dedup inconclusive (H1 too small, H2 not supported) | overall.json / overall_dedup.json `hypotheses`, `theory_verdict` | OK |
| 19 | Non Refund 99.4% vs No Deposit 28.3%; 62.8% Groups; median 186 vs 57; 72.7% duplicates; not causal | deposit_composition.csv | OK numbers; customer-type column (points the other way) left out of the summary (C1) |
| 20 | first action; 181-365 and 1 prev. cancellation hold both ways; third depends on duplicates | dedup_comparison.csv | OK |
| 24 | 19,973 rows; 18 characteristics; none missing | clean_log.json rows_final; mapping.json fields, missing_fields | OK |
| 26-46 | mapping table | mapping.json `fields` | OK (all 19 checked) |
| 48-58 | columns not used (5 leakage, 2 post-booking) with reasons | mapping.json excluded_leakage / excluded_post_booking | OK |
| 60-70 | filter table: 20,000 -> 19,974 (26 zero-guest) -> 19,973 (1 negative adr) | clean_log.json steps | OK (recomputed, identical) |
| 72-79 | other columns: 6 unmapped | mapping.json unmapped; file header | OK (header has 32 columns = 19 + 5 + 2 + 6) |
| 83 | 36.9%, 7,379 of 19,973, CI 36.3% to 37.6%, 2,787,121 | overall.json | OK (recomputed) |
| 85 | decision rule; 67 tested: 6/10/41/10 | overall.json; data-contract section 6 | OK (recomputed, identical counts) |
| 89-96 | high-risk table (n, rate, CI, vs overall, revenue, dup share, AME, dedup verdict) | segments.csv; adjusted.csv; dedup_comparison.csv | OK (all 6 rows checked cell by cell) |
| 98 | rank is not riskiness | n/a | OK |
| 100 | 16 of 16 fits converged; merged control levels with n and rates; associational | adjusted.csv converged/status, merged_controls; segments.csv | OK |
| 102-111 | who books the high-risk segments | flag_composition.csv | OK (all 6 rows checked) |
| 113-133 | overlap pairs >= 25% | flag_overlap.csv | OK (17 of 17 qualifying pairs present, values match) |
| 135 | "same bookings from different angles"; 99.9%, 91.4%, 62.8%, 66.2%, 59.0% | flag_overlap.csv | OK |
| 135 | "Most come through TA/TO (86.6% to 95.9% of the four smaller flags)" | flag_composition.csv | numbers OK; presented as a distinguishing trait without the 81.8% base share of all bookings (C2) |
| 135 | customer type "points the other way for two of them" (Non Refund 88.0%, 1 prev. canc. 51.8%) | flag_composition.csv | overstated/incomplete: Transient is the top type for 5 of 6 flags, incl. >365 (57.1%) and 181-365 (61.1%) (C3) |
| 135 | Groups does not hold adjusted (-0.2 pp [-2.6, +2.2]); overlap with Non Refund 46.3% a possible reading; all 16 converged | adjusted.csv; flag_overlap.csv | OK |
| 137 | figure | fig_segments.png | OK (not audited numerically) |
| 141-152 | low-risk table | segments.csv; adjusted.csv; dedup_comparison.csv | OK (all 10 rows checked) |
| 154 | converged but not holding: Groups, Corporate (channel), Corporate (segment), repeated guests | adjusted.csv holds_when_adjusted | OK (4 of 4; none reverses with a CI excluding 0) |
| 158 | too small to judge: 10 segments with n | segments.csv | OK |
| 162 | theory and rule; H3a/H3b not independent | overall.json theory_verdict | OK |
| 164-173 | hypotheses table | hypotheses.csv | OK |
| 175 | theory verdict not falsified | overall.json | OK (follows rule on line 162) |
| 177 | dedup: >365 below 400; H2 not supported; H3a 95.0%, 2+ has 81 | hypotheses_dedup.csv (237 bookings); hypotheses.csv | OK |
| 181-185 | deposit table | deposit_composition.csv | OK |
| 187 | deposit trap text: 99.4/28.3, 62.8 vs 54.0, 186 vs 57, 93.7 vs 80.2, Transient 88.0 vs 73.4, 72.7 vs 7.6; "I am not sure"; +66.2 pp | deposit_composition.csv; adjusted.csv | OK; not causal |
| 191 | 3,094 (15.5%) copies; definition uses all non-personal columns incl. excluded ones; 3,623 on analysed columns | overall.json duplicate_rows, duplicate_rows_on_analysed_columns | 3,623 recomputed OK; 3,094 not reproducible by the critic (uses excluded columns) (C4) |
| 193-201 | robustness table | overall.json; overall_dedup.json | OK |
| 202 | dedup verdict "inconclusive (H1 and H2 cannot both be judged)" | overall_dedup.json theory_verdict | unclear: H2 was judged (not supported) (C5) |
| 204 | "7 of 68 segment verdicts change" | dedup_comparison.csv (68 rows, 7 changed) | OK number; 68 vs 67 tested and 2 of 7 are pooling artefacts (C6) |
| 206-214 | changed verdicts table | dedup_comparison.csv | OK numbers; "nan" shown as a verdict (C7) |
| 216 | depend on duplicates; party 4+ 41.2%, 694 | dedup_comparison.csv; segments_dedup.csv | OK |
| 218 | hold either way and adjusted holds (8 flags) | dedup_comparison.csv; adjusted.csv | OK |
| 220 | hold either way, adjusted does not (4 flags) | dedup_comparison.csv; adjusted.csv | OK |
| 222 | exceptions depend on duplicates; "I am not sure" | dedup_comparison.csv | OK |
| 226 | not causes; TA/TO 86.6% to 95.9% as "main alternative explanation"; no-show "I am not sure" | flag_composition.csv; validation.json outcome_values | wording OK; TA/TO share without base rate (part of C2) |
| 230-234 | limits: associational, multiple comparisons (67), duplicates, revenue/resold, excluded columns | overall.json | OK |
| 238 | action 1: 181-365, random half, control, measures | segments.csv; dedup_comparison.csv | OK (targets exactly the flagged bin) |
| 239 | action 2: exactly 1 previous cancellation; 59.0% Non Refund, 53.2% Groups | flag_overlap.csv | OK |
| 240 | action 3: 0 special requests, depends on duplicates | dedup_comparison.csv | OK |
| 244-248 | critic section placeholder | n/a | not filled yet (expected) |
| 252 | validation passed, one warning (currency) | validation.json | OK |
| 253 | source unchanged, SHA-256 72e0ccb6760d... | source_check.json | OK |
| 254 | "report_check.json: run after the critic review; result in ..." | n/a | wording trips report_check's causal-phrase check ("result in") (C8) |
| 258 | assumptions | assumptions.md | OK |

No causal verbs ("drives", "raises", "lowers", "causes") are used about segments; "effect" appears only in "average marginal effect" with the associational caveat (line 100).

## Part 2: recomputation

`critic_recompute.py` (own code; reads `mapping.json` and the 19 mapped columns only) -> `critic_recompute.json`.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows loaded | 20,000 | 20,000 | 0 | 64 |
| Removed: 0 guests | 26 | 26 | 0 | 67 |
| Removed: adr missing/negative | 1 | 1 | 0 | 68 |
| Removed: adr > 5000, lead time invalid, outcome/party missing | 0 | 0 | 0 | 65-70 |
| Rows analysed | 19,973 | 19,973 | 0 | 13, 24, 83 |
| Cancellations | 7,379 | 7,379 | 0 | 13, 83 |
| Overall rate (CI) | 36.9% (36.3-37.6) | 36.945% (36.278-37.617) | 0.0 pp | 13, 83 |
| Revenue at risk | 2,787,121 | 2,787,121.09 | 0 | 13, 83 |
| Verdict counts | 6/10/41/10 of 67 | 6/10/41/10 of 67 | 0 | 85, 197 |
| special_requests_bin = 0 | 11,668; 47.6% | 11,668; 47.626% | 0 | 15, 91 |
| lead_time_bin = 181-365 | 3,589; 55.3% | 3,589; 55.336% | 0 | 16, 92 |
| deposit_type = Non Refund | 2,430; 99.4% | 2,430; 99.383% | 0 | 17, 93 |
| market_segment = Groups | 3,295; 60.2% | 3,295; 60.152% | 0 | 94 |
| previous_cancellations_bin = 1 | 1,007; 95.0% | 1,007; 95.035% | 0 | 95 |
| lead_time_bin = >365 | 536; 65.5% | 536; 65.485% | 0 | 96 |
| lead_time_bin = 0-7 | 3,257; 9.4% | 3,257; 9.426% | 0 | 143 |
| is_repeated_guest = Yes | 634; 14.5% | 634; 14.511% | 0 | 144 |
| market_segment = Direct | 2,153; 15.5% | 2,153; 15.513% | 0 | 145 |
| distribution_channel = Direct | 2,496; 17.3% | 2,496; 17.308% | 0 | 146 |
| market_segment = Corporate | 880; 20.0% | 880; 20.000% | 0 | 147 |
| adr_bin = 0-50 | 1,999; 20.8% | 1,999; 20.760% | 0 | 148 |
| special_requests_bin = 2+ | 2,639; 21.3% | 2,639; 21.334% | 0 | 149 |
| special_requests_bin = 1 | 5,666; 22.2% | 5,666; 22.220% | 0 | 150 |
| distribution_channel = Corporate | 1,107; 22.7% | 1,107; 22.674% | 0 | 151 |
| customer_type = Transient-Party | 4,198; 25.0% | 4,198; 24.964% | 0 | 152 |
| Revenue at risk, all 16 flagged segments | as in tables | identical | 0 | 91-96, 143-152 |
| Duplicates on analysed columns | 3,623 | 3,623 | 0 | 191 |

All 67 segments (not only the flagged ones) match `segments.csv` exactly in n, rate, revenue and verdict (max rate difference 0.0 pp). The 3,094 whole-row duplicates and the dedup run cannot be recomputed without reading excluded columns, which the critic may not do.

## Part 3: consistency

- Segment sizes: every one of the 15 characteristics sums to 19,973 in both `segments.csv` and the recomputation. OK.
- Every rate in `segments.csv` lies inside its own CI. OK.
- Numbers repeated across summary, tables and text (36.9%, 19,973, 7,379, 30.3%, 16,879, 47.6%, 55.3%, 99.4%, 28.3%, 62.8%, 186/57, 72.7%, 95.0%, 59.0%, 53.2%, 86.6%-95.9%, -0.2 pp) are identical wherever they appear. OK.
- High-risk / low-risk labels follow the stated rule (>= 10 pp and CI excluding the overall rate, n >= 400): recomputed verdicts identical for all 67 segments. OK.

## Part 4: sense

- The report answers the business question: characteristics linked to the highest rates (high-risk table, overlap) and what to do (three tests). OK.
- Conclusions follow from verdicts: H1 and H2 supported per the stated rule; theory "not falsified" follows; the dedup verdict "inconclusive" follows the rule (mixed: H1 too small, H2 fails), though the parenthetical reason on line 202 is wrong (C5). OK otherwise.
- Limits: associational, multiple comparisons, duplicates and rebooking/resold rooms are all stated (lines 230-233). OK.
- Actions: each targets exactly one flagged bin (181-365; exactly 1 previous cancellation, 2+ excluded; 0 special requests), with a random control half and measures; dependence on duplicates is labelled. OK.
- What the method delivered: 16 of 16 adjusted fits converged (`adjusted.csv`, all `converged=True`, `status=ok`); the report says so. The 4 converged checks that do not hold (Groups, Corporate channel, Corporate segment, repeated guests) are stated next to their flags in the tables and on line 154, and are explicitly kept out of the "hold either way" list (line 220). None reverses with a CI excluding 0. OK.
- Box vs body: "Read this first" is still a placeholder (expected at this stage). When filled it needs a "Not sure" line for each of the three body uncertainties: (1) whether Non Refund rows are real cancelled bookings or released agent blocks (line 187); (2) whether duplicate rows are separate rooms or repeated records (line 222; also lines 15, 18); (3) whether no-shows are coded as cancelled (line 226; assumptions item 1).
- Ranking: lines 14 and 98 say the revenue ranking is not a riskiness ranking. OK.
- Explanations cite shares from `flag_composition.csv`, `flag_overlap.csv`, `deposit_composition.csv`. Two weaknesses: the TA/TO share is offered as a "who books it" explanation without the base share (81.8% of all analysed bookings are TA/TO, from `segments.csv` 16,339 / 19,973), so it hardly separates the flagged segments (C2); and the customer-type column pointing the other way is reported for only two flags when it applies to five (C3), and is left out of the summary deposit line (C1).

## Part 5: checklist

1. Outcome coding: OK. `positive_values` = ["Canceled"], 2 values in the file, overall 36.9% plausible; no-show coding unknown and stated as "I am not sure" (line 226).
2. Leakage: OK. No segment with n >= 400 has a rate of exactly 0% or 100% (recomputed). Non Refund (99.4%, n 2,430) and 1 previous cancellation (95.0%, n 1,007) are close; the report treats Non Refund explicitly as a trap with "I am not sure". Nights are booked weekend + week nights, no total-stay column. Leakage columns excluded.
3. Personal data: OK. `dropped_pii` empty; no personal values appear; agent/company IDs not read or shown.
4. Filters: OK. Every dropped row (26 + 1) is counted with a reason; recomputed identically.
5. No claim relies on an excluded column: C4 (duplicate definition uses excluded and unmapped columns; disclosed).
6. Causal wording: OK (no causal verbs about segments). Checker false positive on line 254: C8.
7. Deposit gap explained by who books each type, not as a cause: OK in the body (line 187); summary omits customer type: C1.
8. Conclusions that change without duplicates are labelled: OK (lines 15, 18, 20, 216, 222, 240).
9. H3a and H3b not counted as two independent pieces of evidence: OK (line 162; both too small to judge).
10. Money labelled "in the file's currency (assumed EUR)": OK.
11. "Other columns in your data" lists every unused column: OK (6 of 6; header has 32 columns, all accounted for).

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | low | line 19 | Summary deposit-trap line explains the gap by who books Non Refund but leaves out the column that points the other way: top customer type is Transient for both deposit types (88.0% vs 73.4%), stated in the body (line 187) but not here. | deposit_composition.csv top_customer_type_share 0.880 / 0.734 | Add "customer type is Transient for both (88.0% and 73.4%), so it does not separate them" to line 19. |
| C2 | medium | lines 135, 226 | TA/TO share (86.6% to 95.9%) is offered as part of "who books" the high-risk flags and, on line 226, as "the main alternative explanation", without the base share: 81.8% of all analysed bookings come through TA/TO, so this column barely distinguishes the flagged segments. The explanation is overstated. | flag_composition.csv; segments.csv distribution_channel=TA/TO n 16,339 of 19,973 (81.8%); critic_recompute.json ta_to_share_all_rows_pct 81.81 | Cite the 81.8% base next to 86.6%-95.9%, and rest the "same bookings" reading on the overlaps that do separate them (Groups, Non Refund, lead time, 0 requests). |
| C3 | medium | line 135 | "The customer-type column points the other way for two of them" understates it: Transient is the top customer type for 5 of the 6 high-risk flags (0 requests 70.3%, 181-365 61.1%, Non Refund 88.0%, 1 prev. cancellation 51.8%, >365 57.1%); only Groups has Transient-Party. The >365 flag (66.2% Groups) is omitted even though it bears on the group-block reading. | flag_composition.csv top_customer_type / share | Say the customer-type column points the other way for every flag except market_segment = Groups, and list the >365 share (57.1% Transient). |
| C4 | low | line 191 (and lines 19, 187, 204-222) | Duplicate rows are defined on every non-personal column, including excluded leakage columns (e.g. `reservation_status_date`, `reservation_status`, `country`, `assigned_room_type`) and unmapped `agent`/`company`. All "depends on duplicates" labels and the "72.7% of Non Refund rows are copies ... fits blocks of identical rooms" reading rest on that definition. It is disclosed and used only for matching, but the critic cannot reproduce 3,094 from mapped columns (only the 3,623 sensitivity count, which matches). | line 191; overall.json duplicate_rows 3094 vs duplicate_rows_on_analysed_columns 3623 | State in Limits that the duplicate count uses excluded columns (including a post-outcome date) and that the 3,623 analysed-column count gives a stricter alternative; say whether any "depends on duplicates" label would change under it. |
| C5 | low | line 202 | Dedup theory verdict reason "(H1 and H2 cannot both be judged)" is inaccurate: H2 was judged (not supported); the verdict is inconclusive because the result is mixed (H1 too small, H2 fails), per the rule on line 162. Lines 18 and 177 state it correctly. | overall_dedup.json hypotheses H1 "too small to judge", H2 "not supported" | Reword to "inconclusive (H1 too small to judge, H2 not supported: a mixed result)". |
| C6 | low | line 204 | "7 of 68 segment verdicts change" uses 68 (union of levels) while 67 segments are tested elsewhere, and 2 of the 7 (meal FB / Other) are pooling artefacts, so 5 real verdicts change. | dedup_comparison.csv (68 rows); overall.json segments_tested 67 | Say "5 of 67 segment verdicts change (plus meal FB pooled into Other)". |
| C7 | low | lines 209-210 | "nan" appears as a verdict in the manager-facing table. | dedup_comparison.csv empty verdict cells | Replace "nan" with "not a separate level (pooled into Other)". |
| C8 | low | line 254 | "result in" is flagged by report_check as a causal phrase (false positive), so the check will keep failing on it. | report_check output: causal phrase 'result in' (line 254) | Reword to "its result is reported in 'Read this first' if it fails". |
