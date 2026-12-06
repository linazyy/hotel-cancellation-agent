# Critic review of results/V2_no_deposit-20261206-1508

Files read: report.md, mapping.json, mapping_suggested.json, assumptions.md, config.json, overall.json, overall_dedup.json, clean_log.json, clean_log_dedup.json, segments.csv, segments_dedup.csv, hypotheses.csv, hypotheses_dedup.csv, adjusted.csv, flag_composition.csv, flag_overlap.csv, dedup_comparison.csv, validation.json, source_check.json, fig_segments.png, and docs/data-contract.md. Independent recomputation: `critic_recompute.py` writes `critic_recompute.json`. It reads only the 18 mapped columns.

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1, 5 | Title, business question | overall.json `business_question` | OK |
| 9 | "Read this first" placeholder | n/a | pending (the analyst fills it after the critic; expected at this stage) |
| 13 | 36.9% of 19,973; CI 36.3-37.6; 2,787,121 (assumed EUR); 30.3% without duplicates | overall.json `overall_rate`, `overall_ci_*`, `revenue_at_risk`; overall_dedup.json `overall_rate` | OK (recomputed) |
| 14 | Top 3 by revenue at risk: 0 requests 47.6% / 1,914,062; 181-365 55.3% / 747,661; Groups 60.2% / 448,730; 1 prev. cancellation 95.0% (1,007); 15 of 15 converged, all 5 hold | segments.csv rank 1-5; adjusted.csv | OK on the numbers. Groups and 181-365 are given only at all-row rates (see C1) |
| 15 | Theory not falsified on all rows; inconclusive without duplicates (H1 too small, H2 not supported); "I am not sure" about duplicates | overall.json / overall_dedup.json `hypotheses`, `theory_verdict` | OK |
| 16 | No deposit column | mapping.json `missing_fields` | OK |
| 17 | First action: Groups reconfirmation test with a control half and a measure | segments.csv, dedup_comparison.csv row Groups, adjusted.csv | OK (target is a flag that holds either way) |
| 21 | 19,973 rows; characteristics list; deposit_type missing | clean_log.json `rows_final`; mapping.json | OK |
| 23-42 | Field mapping table | mapping.json `fields` | OK (copied) |
| 44-54 | Columns not used | mapping.json `excluded_leakage`, `excluded_post_booking` | OK (copied) |
| 56-66 | Row filters: 20,000 -> 19,974 (26, 0 guests) -> 19,973 (1, adr) | clean_log.json | OK (recomputed, identical) |
| 68-75 | Other columns: 6 unmapped | mapping.json `unmapped` (18 mapped + 5 leakage + 2 post-booking + 6 = 31 columns) | OK |
| 79 | 36.9%, 7,379 of 19,973, CI, 2,787,121 | overall.json | OK (recomputed) |
| 81 | Decision rule; 64 tested: 5 / 10 / 40 / 9 | overall.json; config.json; data-contract section 6 | OK |
| 85-91 | High-risk table (n, rate, CI, vs overall, revenue, duplicate share, AME, dedup verdict) | segments.csv rows 2-6; adjusted.csv rows 2-6; dedup_comparison.csv | OK (every cell checked) |
| 93 | Rank is money at stake, not riskiness | n/a | OK |
| 95 | Logit, HC1, AME; 15 of 15 converged; merged control levels | adjusted.csv `converged`, `merged_controls`, `model` | OK |
| 97-105 | Who books the high-risk segments | flag_composition.csv rows 2-6 | OK (copied) |
| 107-120 | Overlap pairs with share >= 25% | flag_overlap.csv | OK (all 10 pairs >= 25% present, none missing) |
| 122 | "mostly come through travel agents... TA/TO top channel in every one (78.1% to 95.9%)" | flag_composition.csv; segments.csv `distribution_channel,TA/TO` n 16,339 of 19,973 = 81.8% | Numbers OK; **unsupported claim**: TA/TO share does not set the flagged segments apart (C2) |
| 122 | "Groups is a large part of the long-lead and previous-cancellation flags: 66.2% ... 53.2% ... 91.4%" | flag_overlap.csv | Numbers OK; "long-lead" covers 181-365, where Groups is only 32.4% and the top market segment is Online TA (C3) |
| 122 | Customer type points the other way: Transient 51.8%-70.3%; Groups 54.3% Transient-Party; Transient-Party low-risk 25.0% | flag_composition.csv; segments.csv | OK |
| 122 | All five hold; "I am not sure" why 1 prev. cancellation = 95.0% / 56.2% duplicates | adjusted.csv; segments.csv | OK (needs a "Read this first" line, see Part 4) |
| 124 | Figure | fig_segments.png vs segments.csv | OK (15 flagged bars, rates and CIs match) |
| 130-139 | Low-risk table | segments.csv rows 7-16; adjusted.csv rows 7-16; dedup_comparison.csv | OK (every cell checked) |
| 141 | Corporate flags do not hold once adjusted | adjusted.csv rows 14-15 | OK |
| 145 | Too small to judge: 9 segments with n | segments.csv rows 57-65 | OK |
| 149 | Theory and decision rule for H; H3a/H3b not independent | n/a | OK |
| 153-160 | Hypotheses table | hypotheses.csv | OK (copied) |
| 162 | Theory verdict not falsified | overall.json | OK |
| 164 | Without duplicates: >365 too small; 1 and 2+ requests below overall but less than 10 pp | hypotheses_dedup.csv (-7.5 pp, -9.2 pp, >365 n 237) | OK |
| 168 | 3,094 (15.5%) exact copies; 3,623 on analysed columns | overall.json `duplicate_rows`, `duplicate_share`, `duplicate_rows_on_analysed_columns` | Numbers OK (3,623 recomputed). The duplicate test uses excluded columns (C4) |
| 172-178 | Side-by-side table | overall.json, overall_dedup.json | OK |
| 179 | Dedup verdict "inconclusive (H1 and H2 cannot both be judged)" | overall_dedup.json `theory_verdict`; rule on line 149 | **unclear**: H2 was judged and fails, so it is a mixed result (C5) |
| 181-191 | "7 of 65 segment verdicts change"; table with "nan" | dedup_comparison.csv | Numbers OK; **unclear**: 2 of the 7 are pooling artefacts (meal FB / Other), and "nan" is shown to the reader (C6) |
| 193 | Depend on duplicates; party size 4+ high-risk only without (41.2% vs 30.3%) | dedup_comparison.csv; segments_dedup.csv row 3 | OK |
| 195 | Hold either way; Corporate not counted | dedup_comparison.csv; adjusted.csv | OK |
| 197 | Exceptions; duplicate shares 51.0%, 56.2%, 55.8% | segments.csv `duplicate_share` | OK |
| 201 | "A long lead time or zero special requests does not make a guest cancel" | n/a | **causal wording** (claims there is no causal effect, which the design cannot show either) (C7) |
| 201 | Booking-source alternative: TA/TO 78.1% to 95.9% | flag_composition.csv | **unsupported claim** (same base-rate problem as line 122, C2) |
| 205-209 | Limits: associational, multiple comparisons, duplicates, rebooking, excluded columns | n/a | OK, but no-show coding is not stated anywhere in the report (C8) |
| 213 | Actions target only flags that hold either way | dedup_comparison.csv | OK |
| 215 | Action 1 Groups: 60.2%, 3,295 bookings; random halves; measures | segments.csv | Numbers OK; **overstated**: 51.0% are duplicates; without them the segment is 40.8% on 1,613 (C1) |
| 216 | Action 2 lead 181-365: 55.3%, 3,589 | segments.csv | Numbers OK; **overstated**: without duplicates 44.2% on 2,486 (C1) |
| 217 | Action 3: 1 prev. cancellation 95.0%, 1,007; 56.2% duplicates; 441 remain | segments.csv; segments_dedup.csv row 5 | OK |
| 219 | 0 requests not recommended | dedup_comparison.csv | OK |
| 223-227 | Critic review section placeholder | n/a | pending (expected) |
| 231 | validation passed; one warning (currency); "I am not sure" about EUR | validation.json | OK |
| 232 | Source unchanged | source_check.json `unchanged: true` | OK |
| 233 | report_check.json "see the result recorded after the final check below" | no report_check.json in RUN | **not in the files** (C9) |
| 237 | See assumptions.md | assumptions.md | OK |

## Part 2: recomputation

`critic_recompute.py` reads `mapping.json` and `config.json`, then only the 18 mapped columns of `data/derived/variants/V2_no_deposit.csv`. It codes `is_canceled` in [1] as cancelled and applies the filters in the order given in assumptions/report: outcome missing, party missing, party = 0, adr missing or negative, adr > 5000, lead time missing or negative. It bins with its own code (lead 0-7/8-30/31-90/91-180/181-365/>365; adr 0-50/>50-100/...; requests and previous cancellations 0/1/2+), pools categorical levels with fewer than 100 rows into "Other", and uses a Wilson 95% CI.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows after filters | 19,973 | 19,973 | 0 | 21, 79 |
| Removed: 0 guests / adr invalid | 26 / 1 | 26 / 1 | 0 | 63-64 |
| Cancellations | 7,379 | 7,379 | 0 | 79 |
| Overall rate (CI) | 36.9% (36.3-37.6) | 36.945% (36.278-37.617) | 0 | 13, 79 |
| Revenue at risk, overall | 2,787,121 | 2,787,121.09 | 0 | 13, 79 |
| Duplicates on analysed columns | 3,623 | 3,623 | 0 | 168 |
| special_requests_bin = 0 | 11,668; 47.6%; 1,914,062 | 11,668; 47.626%; 1,914,061.65 | 0 | 14, 87 |
| lead_time_bin = 181-365 | 3,589; 55.3%; 747,661 | 3,589; 55.336%; 747,661.08 | 0 | 14, 88 |
| market_segment = Groups | 3,295; 60.2%; 448,730 | 3,295; 60.152%; 448,730.04 | 0 | 14, 89 |
| previous_cancellations_bin = 1 | 1,007; 95.0%; 225,355 | 1,007; 95.035%; 225,354.74 | 0 | 14, 90 |
| lead_time_bin = >365 | 536; 65.5%; 58,558 | 536; 65.485%; 58,557.99 | 0 | 91 |
| lead_time_bin = 0-7 | 3,257; 9.4% | 3,257; 9.426% | 0 | 130 |
| is_repeated_guest = Yes | 634; 14.5% | 634; 14.511% | 0 | 131 |
| market_segment = Direct | 2,153; 15.5% | 2,153; 15.513% | 0 | 132 |
| distribution_channel = Direct | 2,496; 17.3% | 2,496; 17.308% | 0 | 133 |
| market_segment = Corporate | 880; 20.0% | 880; 20.000% | 0 | 134 |
| adr_bin = 0-50 | 1,999; 20.8% | 1,999; 20.760% | 0 | 135 |
| special_requests_bin = 2+ | 2,639; 21.3% | 2,639; 21.334% | 0 | 136 |
| special_requests_bin = 1 | 5,666; 22.2% | 5,666; 22.220% | 0 | 137 |
| distribution_channel = Corporate | 1,107; 22.7% | 1,107; 22.674% | 0 | 138 |
| customer_type = Transient-Party | 4,198; 25.0% | 4,198; 24.964% | 0 | 139 |
| Verdict by the stated rule (all 15) | as in report | identical | none | 85-139 |
| TA/TO share, all rows (context for C2) | not reported | 81.8% | n/a | 122, 201 |

Every count matches exactly, and every rate is within 0.1 pp. Revenue at risk matches for all 15 segments. The exact-row duplicate count (3,094) uses unmapped and excluded columns, so I did not recompute it. I am not allowed to read those columns.

## Part 3: consistency

- **Segment sizes add up:** every characteristic in segments.csv (lead time, adr, nights, party size, requests, previous cancellations, previous bookings, repeated guest, hotel, market segment, channel, customer type, meal, arrival month) sums to 19,973. My recomputation gives the same for the 10 characteristics I rebuilt.
- **Rates inside their CI:** all 64 rows of segments.csv and all 15 rows in the report have ci_low <= rate <= ci_high. The overall rate is also inside its CI.
- **Same number everywhere:** 36.9%, 19,973, 2,787,121, 30.3%, 47.6%/1,914,062, 55.3%/747,661, 60.2%/448,730, 95.0%/1,007, 56.2%, 51.0%, 55.8%, 441, 15 of 15, and 5/10/40/9 are identical across the summary, tables and text. "Read this first" is not filled yet.
- **Labels follow the rule:** every high-risk segment is >= +10 pp with CI low > 36.9%, and every low-risk segment is <= -10 pp with CI high < 36.9%. No segment with n >= 400 and |diff| >= 10 pp is left unflagged. Lead 8-30 (-9.8 pp) and Resort Hotel (-8.9 pp) are correctly not flagged.

## Part 4: sense

- **Business question:** answered. The report says which characteristics go with the highest rates and gives tests a revenue manager could run.
- **Conclusions follow from the verdicts:** H1/H2 "supported" on all rows matches hypotheses.csv, and "not falsified" follows the rule on line 149. The dedup "inconclusive" is right, but its stated reason is not (C5).
- **Limits:** the report states that results are associational, the multiple-comparisons problem, duplicates and rebooking. It does not say how no-shows are coded, and assumptions.md item 6 is unsure about this (C8).
- **Actions:** each one is a randomised test with a control and a measure, targets the exact flagged bin (exactly 1 previous cancellation, not 2+; 181-365, not >365), and targets only flags that hold either way. However, actions 1 and 2 quote only all-row rates for segments whose excess roughly halves without duplicates (Groups +23.2 pp -> +10.5 pp; 181-365 +18.4 pp -> +13.9 pp) (C1).
- **What the method delivered:** 15 of 15 adjusted fits converged (adjusted.csv, all `converged=True`, `status=ok`), and the report says so. The two converged checks that do not hold (market segment and distribution channel Corporate) are shown in their own rows, again on line 141, and are explicitly excluded from "hold either way" on line 195. Nothing is hidden.
- **Read this first must later cover every "I am not sure":** (a) whether the duplicates are separate rooms or repeated records (line 15); (b) why 1 previous cancellation goes with 95.0% and 56.2% duplicates (line 122); (c) whether the amounts are in EUR (line 231); (d) no-show coding, once C8 is added to the body.
- **Ranking read correctly:** yes. Lines 14 and 93 say that the rank shows money at stake, not riskiness, and line 14 names the highest-rate segment separately.
- **Explanations cite a share:** yes, from flag_composition.csv and flag_overlap.csv. However, the channel argument ignores the base rate (TA/TO is 81.8% of all rows, and the low-risk segments with 1 and 2+ requests are 87% TA/TO) (C2). The market-segment column points partly the other way for the two largest flags (C3).
- Noted, not an issue: in the adjusted model, previous_cancellations 2+ (54.3% cancelled) is merged into 0 (33.8%). This is disclosed on line 95 and affects 81 rows.

## Part 5: checklist

1. Outcome coding: OK for `positive_values = [1]` (values 0/1; 37.0% before filters, 36.9% after, which is plausible). Whether no-shows are coded as cancelled is not stated in the report: C8.
2. Leakage: OK. No segment with n >= 400 has a rate of exactly 0% or 100% (checked in segments.csv and recomputed). The highest is 95.0% (1 previous cancellation), which is flagged as uncertain on line 122. Nights are booked weekend + week nights, not a total-stay column.
3. Personal data: OK. `dropped_pii` is empty, no column looks personal, and no agent/company values are printed.
4. Filters: OK. All 27 dropped rows have a counted reason (clean_log.json, recomputed).
5. No claim relies on an excluded column: the findings do not. The duplicate definition behind every "depends on duplicates" label does use excluded and unmapped columns: C4.
6. Causal wording: C7 (line 201, "does not make a guest cancel"). report_check found no other causal phrases, and I found none either.
7. Deposit gap: not applicable (no deposit column). The report says so on lines 16 and 201. OK.
8. Conclusions that change without duplicates are labelled: OK (lines 14, 15, 87, 193, 197, 219).
9. H3a/H3b not counted as two independent pieces of evidence: OK (line 149). Neither enters the verdict.
10. Money labelled: OK. Every amount is "in the file's currency (assumed EUR)".
11. "Other columns in your data" lists every unused column: OK (all 6 unmapped columns; 31 = 18 + 5 + 2 + 6).

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | lines 14, 215, 216 | The two flags behind the first two actions are described only by their all-row rates (Groups 60.2%, lead 181-365 55.3%), although 51.0% and 30.7% of their rows are duplicates. Without duplicates their excess over the overall rate shrinks sharply. Groups only just clears the 10 pp rule. | dedup_comparison.csv: Groups 40.8% on 1,613 vs 30.3% overall (+10.5 pp, CI low 38.4%); 181-365 44.2% on 2,486 (+13.9 pp); segments_dedup.csv rows 2 and 4 | Give the without-duplicates rate and n next to these flags in the summary and in actions 1-2 (as action 3 already does), and note that Groups is only 0.5 pp above the threshold without duplicates. |
| C2 | medium | lines 122, 201 | The "booking source" explanation ("the high-risk segments ... mostly come through travel agents and tour operators", TA/TO 78.1% to 95.9%) does not set the flagged segments apart. TA/TO is 81.8% of all bookings. The largest flag (0 requests, 78.1%) is below that base. The low-risk segments with 1 and 2+ requests (87.2%, 86.7%) and Transient-Party (81.6%) are at least as TA/TO-heavy. | segments.csv `distribution_channel,TA/TO` n 16,339 of 19,973; flag_composition.csv rows 2, 7, 8, 9; critic_recompute.json `ta_to_share_all_rows_pct` | State the TA/TO base share (81.8%) and that low-risk segments have similar shares. Drop or weaken "mostly come through travel agents" as an explanation. Keep the Groups overlap, which the files do support. |
| C3 | low | line 122 | "Groups is a large part of the long-lead ... flags" cites only >365 (66.2%). For lead 181-365 only 32.4% are Groups. For the two largest flags (0 requests, 181-365) the top market segment is Online TA (29.3%, 35.0%), a column that points away from the group-booking reading but is not mentioned. | flag_composition.csv rows 2-3; flag_overlap.csv row 7 | Say "the >365 flag" instead of "long-lead", and add that Online TA is the top market segment in the 0-requests and 181-365 flags. |
| C4 | low | line 168 | Every "depends on duplicates" label rests on a duplicate test that uses all non-personal columns, including excluded leakage and post-booking columns (reservation_status, reservation_status_date, booking_changes, days_in_waiting_list) and unmapped ones. The report gives the alternative count (3,623 on analysed columns) but not whether any verdict changes under it. | overall.json `duplicate_rows` 3,094 vs `duplicate_rows_on_analysed_columns` 3,623; per-segment duplicate share on mapped columns differs (e.g. Groups 57.8% vs 51.0%, critic_recompute.json) | State whether the robustness verdicts change if duplicates are defined on the analysed columns, or say that this was not checked. |
| C5 | low | line 179 | The stated reason for the dedup theory verdict, "H1 and H2 cannot both be judged", is wrong. H2 was judged and is "not supported" (a failure), and H1 is too small. By the rule on line 149 the verdict is inconclusive because the result is mixed. | overall_dedup.json `hypotheses`; line 15 states it correctly | Reword to "inconclusive (H2 not supported, H1 too small to judge)". |
| C6 | low | lines 181-191 | "7 of 65 segment verdicts change" counts meal = FB and meal = Other. These are artefacts of rare-level pooling: FB drops below 100 rows without duplicates and is pooled into Other. The table also prints "nan" to the reader. | dedup_comparison.csv rows 3-4; segments_dedup.csv row 56 (meal Other n 76) | Say that 5 real verdicts change, explain the meal FB/Other row, and replace "nan" with "not a separate level". |
| C7 | medium | line 201 | "A long lead time or zero special requests does not make a guest cancel" is a causal claim (that there is no effect), which an observational design cannot support any more than a positive one. | design is associational (line 205) | Reword to "These data do not show that a long lead time or zero special requests makes a guest cancel". |
| C8 | medium | lines 205-209 (absent) | The report never says whether no-shows are counted as cancelled. assumptions.md item 6 says "I am not sure that every no-show is coded 1", and the excluded reservation_status column has a No-Show level. If no-shows are coded 0, the rate and every segment rate are understated. | assumptions.md item 6; mapping_suggested.json `distinct_values.reservation_status` | Add a limit line on outcome coding (no-shows assumed to be in `is_canceled = 1`, not verified) and a matching "Not sure" line in "Read this first". |
| C9 | low | line 233 | Refers to `report_check.json` and to "the result recorded after the final check below". No such file exists in the run folder, and nothing follows. | RUN file list | Run the final report_check and record its result, or remove the line. |
