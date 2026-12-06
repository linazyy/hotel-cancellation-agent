# Critic review of results/hotels-20261206-1201

Files read: report.md, mapping.json, mapping_suggested.json, assumptions.md, config.json, overall.json, overall_dedup.json, clean_log.json, clean_log_dedup.json, validation.json, source_check.json, segments.csv, dedup_comparison.csv (used instead of segments_dedup.csv), hypotheses.csv, hypotheses_dedup.csv, adjusted.csv, flag_composition.csv, flag_overlap.csv, deposit_composition.csv, fig_segments.png, and `docs/data-contract.md`. The source CSV was read only by `critic_recompute.py`, only the 19 columns mapped in `fields`. `report_check.py` reports 657 numbers, 0 untraceable, 0 causal phrases; it fails only on the unfilled ANALYST placeholders and the missing critic_review.md (expected at this stage).

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1-5 | Title, business question | overall.json `business_question` | OK |
| 9 | ANALYST placeholder ("Read this first") | n/a | expected at this stage (see Part 4) |
| 13 | 37.1% of 119,204, CI 36.8-37.3, 16,721,230 assumed EUR; 31,980 (26.8%) copies; 27.5% without | overall.json `overall_rate`, `overall_ci_*`, `revenue_at_risk`, `duplicate_rows`, `duplicate_share`; overall_dedup.json `overall_rate` | OK |
| 14 | Top 3 by revenue at risk, not riskiest; amounts overlap | segments.csv `rank_revenue_at_risk` | OK |
| 15 | No special requests 47.8%, 11,517,948; not flagged without dups (33.3% vs 27.5%) | segments.csv row sr=0; dedup_comparison.csv row sr=0; overall_dedup.json | OK |
| 16 | Lead 181-365 55.5%, 4,419,447; holds, adjusted +8.0 pp | segments.csv; dedup_comparison.csv; adjusted.csv `ame_pp` 7.96 | OK |
| 17 | Non Refund 99.4%, 3,598,937; adjusted +65.4 pp | segments.csv; adjusted.csv 65.38 | OK |
| 18 | Theory verdict not falsified; inconclusive without dups; H1 holds, H2 does not | overall.json / overall_dedup.json `hypotheses`, `theory_verdict` | OK |
| 19 | Deposit trap: 99.4 vs 28.4; 62.9% Groups; median lead 183 vs 57; 92.9% dups; "not evidence that deposits are linked to cancellations by themselves" | deposit_composition.csv | numbers OK; wording unclear (C5) |
| 20 | First action: lead 181-365 reconfirmation, random half, holds either way | dedup_comparison.csv; Actions | OK |
| 21 | Flags that depend on keeping duplicates; four that hold either way | dedup_comparison.csv `verdict_changed` | OK, but incomplete: omits the 4 segments flagged only without duplicates (C1) |
| 25 | 119,204 rows; characteristics found; missing none | clean_log.json `rows_final`; mapping.json `missing_fields` | OK |
| 27-47 | Field mapping table | mapping.json `fields` | OK (copied) |
| 49-59 | Columns not used (5 leakage, 2 post-booking) with reasons | mapping.json `excluded_leakage`, `excluded_post_booking` | OK (copied) |
| 61-71 | Row filters 119,390 -> 119,204 (4 + 180 + 1 + 1 removed) | clean_log.json `steps` | OK; recomputed identically |
| 73-80 | Other columns in your data: 6 columns | mapping.json `unmapped`; 32 columns in mapping_suggested.json `column_types` = 19 mapped + 5 + 2 + 6 | OK |
| 84 | 37.1%, 44,194 of 119,204, CI 36.8-37.3, 16,721,230 | overall.json | OK |
| 86 | Decision rule; 68 tested: 8 / 15 / 41 / 4 | overall.json `segments_*`; docs/data-contract.md section 6 | OK |
| 92-99 | High-risk table (8 rows) | segments.csv, adjusted.csv, dedup_comparison.csv | OK (every cell checked) |
| 101 | Rank by revenue at risk, not riskiness | n/a | OK |
| 103 | 23 of 23 fits converged; Other (n 1) merged into TA/TO | adjusted.csv `converged`, `status`, `merged_controls` | OK |
| 107-116 | Who books the high-risk segments | flag_composition.csv | OK (every cell checked) |
| 118-145 | Overlap pairs >= 25% (24 pairs) | flag_overlap.csv | OK: all 24 pairs with share >= 0.25 present, none extra |
| 147 | "largely the same bookings seen from different angles"; 99.8%, 92.1%; Groups 62.9 / 67.0 / 60.8 / 53.5%; Transient 88.5%; TA/TO 69.2-96.7%; Corporate 44.8% | flag_overlap.csv, flag_composition.csv | numbers OK; "largely the same bookings" overstated for the two largest flags (C2) |
| 147 | Groups +24.0 pp vs overall vs +2.2 pp adjusted; >365 +30.6 vs +7.4 | segments.csv `diff_pp`; adjusted.csv `ame_pp` | numbers OK; compares different baselines (C3) |
| 147 | "TA/TO book blocks they later release is a possible reading, not checked" | n/a | OK (hedged) |
| 149 | pc=1 94.4%, 58.4% Non Refund; I am not sure count known at booking | segments.csv; flag_composition.csv | OK |
| 151 | Figure | fig_segments.png (23 flagged bars, consistent with segments.csv) | OK |
| 157-171 | Low-risk table (15 rows) | segments.csv, adjusted.csv, dedup_comparison.csv | OK (every cell checked) |
| 173 | Channel Corporate and Complementary do not hold adjusted | adjusted.csv `holds_when_adjusted` | OK |
| 177 | Too small: Refundable 162, Aviation 235, GDS 193, Other 1 | segments.csv | OK |
| 181 | Theory and rule; H3a/H3b one idea | n/a | OK |
| 185-192 | Hypotheses table | hypotheses.csv | OK |
| 194 | Theory verdict not falsified | overall.json `theory_verdict` | OK (follows rule in line 181) |
| 196 | Without dups 22.4% and 20.4% vs 27.5%; H2 not supported; 2+ prev cancellations too small without dups | hypotheses_dedup.csv; overall_dedup.json | numbers OK; omits that 2+ prev cancellations is at/below overall without dups (C4) |
| 200-204 | Deposit table | deposit_composition.csv | OK (copied) |
| 206 | 99.4 vs 28.4; Groups 62.9 vs Online TA 53.9; 183 vs 57; 92.9 vs 17.6; Transient 88.5 and 73.3; +65.4 pp; Refundable 162 | deposit_composition.csv; adjusted.csv | numbers OK; "is linked to cancelling in itself" unclear (C5); fair test targets unflagged bins (C6) |
| 210 | 31,980 (26.8%) copies; definition uses all non-personal columns incl. excluded ones; 37,181 on analysed columns | overall.json `duplicate_rows`, `duplicate_rows_on_analysed_columns`; clean_log.json | numbers OK (37,181 recomputed); dedup relies on excluded columns (C7) |
| 214-221 | Main vs without duplicates | overall.json, overall_dedup.json | OK |
| 223-236 | 10 of 68 verdicts change; table | dedup_comparison.csv | OK |
| 238 | Depend on keeping duplicates; four new flags without dups | dedup_comparison.csv; hypotheses_dedup.csv | OK |
| 240 | Hold either way (and adjusted) list | dedup_comparison.csv; adjusted.csv | OK: every listed flag keeps its verdict and has `holds_when_adjusted = yes` |
| 242 | Not listed: channel Corporate, Complementary | adjusted.csv | OK |
| 244 | Summary and actions rely mainly on flags that hold either way | n/a | OK |
| 248 | "Groups-segment bookings through travel agents and tour operators make up ... 62.9%, 67.0%, 53.5%" | flag_overlap.csv gives Groups share only | not in the files as stated (C8) |
| 248 | Revenue at risk is booked, not lost | n/a | OK |
| 252-256 | Limits: associational, multiple comparisons (68), duplicates, revenue at risk, excluded columns | overall.json `segments_tested` | OK |
| 260 | Action 1: lead 181-365, +8.0 pp, random half, control, measures; may add >365 | adjusted.csv; dedup_comparison.csv | OK |
| 261 | Action 2: pc=1, +57.9 pp, random half, control, measures; check count first | adjusted.csv | OK |
| 262 | Action 3: Non Refund group blocks through TA/TO | segments.csv deposit_type = Non Refund | targets a subset of the flagged bin defined by a unit not in the file (C9); RevPAR measure mixes arms (C10) |
| 266-270 | Critic review section, ANALYST placeholder | n/a | expected at this stage |
| 274 | validation passed, one warning (currency) | validation.json | OK |
| 275 | Source unchanged, 7c2ae42a7353... | source_check.json | OK |
| 276-280 | report_check, assumptions pointer | n/a | OK |

## Part 2: recomputation

`critic_recompute.py` reads only the 19 mapped columns, codes `is_canceled` in [1] as cancelled, applies the filters in the order of report lines 66-71, bins as in config.json and the report labels, pools categorical levels with < 100 bookings into "Other", and applies the decision rule of line 86. Output: `critic_recompute.json`.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows loaded | 119,390 | 119,390 | 0 | 65 |
| Removed: party missing / party zero / adr invalid / adr extreme / lead time | 4 / 180 / 1 / 1 / 0 | 4 / 180 / 1 / 1 / 0 | 0 | 67-71 |
| Rows analysed | 119,204 | 119,204 | 0 | 13, 25, 84 |
| Cancellations | 44,194 | 44,194 | 0 | 84 |
| Overall rate (95% CI) | 37.1% (36.8-37.3) | 37.074% (36.80-37.35) | 0.0 pp | 13, 84 |
| Revenue at risk | 16,721,230 | 16,721,229.62 | 0 | 13, 84 |
| Segments tested / high / low / not flagged / too small | 68 / 8 / 15 / 41 / 4 | 68 / 8 / 15 / 41 / 4 | 0 | 86 |
| special_requests_bin = 0 | 70,199; 47.8% | 70,199; 47.77% | 0 | 15, 92 |
| lead_time_bin = 181-365 | 21,533; 55.5% | 21,533; 55.46% | 0 | 16, 93 |
| deposit_type = Non Refund | 14,586; 99.4% | 14,586; 99.36% | 0 | 17, 94 |
| market_segment = Groups | 19,790; 61.1% | 19,790; 61.11% | 0 | 95 |
| previous_cancellations_bin = 1 | 6,048; 94.4% | 6,048; 94.44% | 0 | 96 |
| lead_time_bin = >365 | 3,147; 67.7% | 3,147; 67.65% | 0 | 97 |
| meal = FB | 798; 59.9% | 798; 59.90% | 0 | 98 |
| previous_cancellations_bin = 2+ | 431; 52.9% | 431; 52.90% | 0 | 99 |
| previous_bookings_not_canceled_bin = 1 | 1,538; 5.1% | 1,538; 5.14% | 0 | 157 |
| previous_bookings_not_canceled_bin = 2+ | 2,074; 5.8% | 2,074; 5.83% | 0 | 158 |
| lead_time_bin = 0-7 | 19,632; 9.6% | 19,632; 9.59% | 0 | 159 |
| customer_type = Group | 574; 10.1% | 574; 10.10% | 0 | 160 |
| market_segment = Complementary | 728; 12.2% | 728; 12.23% | 0 | 161 |
| is_repeated_guest = Yes | 3,754; 14.7% | 3,754; 14.65% | 0 | 162 |
| market_segment = Direct | 12,581; 15.4% | 12,581; 15.36% | 0 | 163 |
| distribution_channel = Direct | 14,610; 17.5% | 14,610; 17.49% | 0 | 164 |
| market_segment = Corporate | 5,282; 18.8% | 5,282; 18.76% | 0 | 165 |
| special_requests_bin = 2+ | 15,825; 21.2% | 15,825; 21.16% | 0 | 166 |
| adr_bin = 0-50 | 11,830; 21.3% | 11,830; 21.27% | 0 | 167 |
| special_requests_bin = 1 | 33,180; 22.0% | 33,180; 22.04% | 0 | 168 |
| distribution_channel = Corporate | 6,651; 22.1% | 6,651; 22.06% | 0 | 169 |
| meal = Undefined | 1,169; 24.5% | 1,169; 24.47% | 0 | 170 |
| customer_type = Transient-Party | 25,083; 25.4% | 25,083; 25.44% | 0 | 171 |
| Revenue at risk, all 23 flagged segments | as in tables | identical to the euro (rounded) | 0 | 92-99, 157-171 |
| Median lead time Non Refund / No Deposit | 183 / 57 | 183 / 57 | 0 | 19, 206 |
| Duplicate rows on analysed columns | 37,181 | 37,181 | 0 | 210 |
| Groups and TA/TO share of Non Refund / >365 / pc=1 | 62.9 / 67.0 / 53.5% (labelled "Groups-segment bookings through TA/TO") | 58.5 / 63.9 / 51.7% | -4.4 / -3.1 / -1.8 pp | 248 (C8) |

All counts match and no rate differs by more than 0.1 pp. Not recomputable within my rules: the full-row duplicate count (31,980) and everything without duplicates in the main robustness column, because the full-row definition uses excluded columns I may not read; and the adjusted check (not required). As a substitute I dropped duplicates on the 19 mapped columns (82,023 rows, 28.6% cancelled): Non Refund, lead 181-365, lead >365 and pc=1 stay high-risk; special requests 0, 1, 2+ and market segment Groups are not flagged; pc=2+ is too small (276 bookings, 26.4%). Same direction as the report's robustness column.

## Part 3: consistency

- Segment sizes: for each of the 15 characteristics the bins add up to 119,204 (recomputed; also checked by hand for segments.csv, e.g. deposit 104,456 + 14,586 + 162). OK.
- Every rate lies inside its own Wilson CI in segments.csv, hypotheses.csv and the report tables. OK.
- Numbers repeated across summary, tables, text and robustness section are identical (37.1%, 27.5%, 99.4% / 28.4%, 62.9%, 183 / 57, 92.9%, 33.3%, +8.0, +65.4, +57.9, 31,980, 26.8%). OK.
- High-risk / low-risk labels: my own application of the rule in line 86 to my own segment rates gives exactly the same 8 high-risk, 15 low-risk and 4 too-small segments. OK.

## Part 4: sense

- **Business question:** answered: which characteristics are linked (high-risk table, ranked by revenue at risk with the ranking caveat) and what to do (three tests). OK.
- **Conclusions vs verdicts:** every "supported" matches hypotheses.csv; the theory verdict follows the rule in line 181 in both runs. OK.
- **Limits:** associational, multiple comparisons, duplicates, rebooking (revenue at risk is booked revenue) are all stated (lines 248, 252-256). OK. The no-show coding uncertainty from assumptions.md item 2 is not in the report (C11).
- **Actions:** actions 1 and 2 target exactly the flagged bins (lead 181-365, optionally >365; previous cancellations = 1), each with a random control half and measures. Action 3 targets a narrower, partly undefined subset of the Non Refund flag (C9) and uses a measure shared by both arms (C10). The deposit-trap "fair test" targets unflagged bins (C6).
- **What the method failed to deliver:** adjusted.csv has 23 rows, all `converged = True`, `status = ok`, and the report says "23 of 23 fits converged". The two converged checks that do not hold (distribution_channel = Corporate, CI includes 0) or reverse (market_segment = Complementary, +13.6 pp) are stated next to their flags (table cells, line 173) and explicitly kept out of "hold either way" (line 242). OK. Nothing hidden.
- **Read this first vs body:** still a placeholder (expected). When filling it, the body's distinct "I am not sure" points that need a "Not sure" line are: (1) whether the deposit field records what was actually charged (lines 19, 206); (2) whether the previous-cancellations count is known at booking time for group blocks (lines 149, 261). The no-show coding uncertainty (assumptions.md item 2) should be added to the body and to the box as well (C11).
- **Ranking:** read correctly; lines 14 and 101 say revenue at risk grows with size and is not a measure of riskiness. OK.
- **Explanations cite a share:** yes, every "who books it" sentence cites flag_composition.csv, flag_overlap.csv or deposit_composition.csv, and the customer-type column that points the other way is reported (lines 147, 206). But the composition of the two largest flags (special requests 0, lead 181-365), which also points the other way (mostly No Deposit, mostly not Groups), is left out of the "same bookings" narrative (C2).

## Part 5: checklist

1. Outcome coding: OK (`positive_values` [1], values 0/1, 37.1% plausible); no-show treatment not stated in the report: C11.
2. Leakage: OK. No segment at exactly 0% or 100% with >= 400 bookings (Non Refund 99.36%, n 14,586, is near but not at 100%; only distribution_channel = Other is 0%, n 1). Nights are derived from booked weekend + week nights. The report itself flags the previous-cancellations count as possibly not known at booking (line 149).
3. Personal data: OK (`dropped_pii` empty; no column name matches the contract's personal-data patterns; agent/company values are not printed).
4. Filters: OK (186 rows removed, each with a reason; recomputed identically).
5. No claim relies on an excluded column: C7 (duplicate definition uses excluded and outcome-recorded columns).
6. Causal wording: OK (no "drives", "raises", "lowers", "causes"; the adjusted check is called associational). Wording issue that is not causal: C5.
7. Deposit gap: OK, explained by who books each type, not presented as a cause.
8. Duplicate-dependent conclusions labelled: OK (lines 15, 21, 196, 238).
9. H3a and H3b: OK (line 181 says they are not independent evidence; theory verdict uses H1 and H2 only).
10. Money labelled: OK ("in the file's currency (assumed EUR)" everywhere an amount appears).
11. Other columns in your data: OK (all 6 unused columns listed; 19 + 5 + 2 + 6 = 32 columns).

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | low | line 21 | The summary's list of duplicate-dependent flags gives only flags that disappear without duplicates, not the four that appear only without them, so a reader of the summary alone misses two extra high-risk segments. | dedup_comparison.csv: adr_bin = >200 and party_size_bin = 4+ become high-risk, customer_type = Contract and market_segment = Offline TA/TO become low-risk (also in line 238). | Add one clause to line 21: "without duplicates, adr >200 and party size 4+ also become high-risk, Contract and Offline TA/TO low-risk." |
| C2 | medium | line 147 | "The high-risk segments are largely the same bookings seen from different angles" is overstated. The overlap is large only in one direction (small flags sit inside "no special requests"). The two largest flags, ranked 1 and 2 by revenue at risk, are mostly not Non Refund and not Groups, and the composition that points the other way is left out. | flag_overlap.csv: special_requests_bin = 0 is 20.7% Non Refund, 26.0% Groups; lead 181-365 is 26.1% Non Refund, 32.3% Groups. flag_composition.csv: their top deposit type is No Deposit (79.1%, 73.8%) and top market segment Online TA (29.5%, 34.7%). | Narrow it: "the smaller flags (Non Refund, Groups, >365, 1 previous cancellation, FB) overlap heavily; the two largest (no special requests, lead 181-365) are mostly No Deposit bookings (79.1%, 73.8%) and only 26.0% / 32.3% Groups." |
| C3 | low | line 147 | Shrinkage is shown by comparing the gap vs the overall rate (+24.0, +30.6 pp) with the adjusted AME, which is a gap vs the rest of the bookings. The two use different baselines. | adjusted.csv `raw_diff_vs_rest_pp`: Groups +28.8, >365 +31.4; `ame_pp` +2.2, +7.4. | Compare like with like: "raw gap vs the rest +28.8 pp, adjusted +2.2 pp" (and +31.4 vs +7.4 for >365). |
| C4 | low | line 196 | For H3a without duplicates the report says only that 2+ previous cancellations is "too small to judge". It does not say that its rate is then at or below the overall rate, so the all-rows high-risk flag (52.9%) is carried almost entirely by duplicate rows. | hypotheses_dedup.csv H3a 2+: n 276, 26.4%, diff -1.1 pp vs 27.5% overall. | Add "(26.4% against 27.5% overall, 276 bookings)" after "too small to judge without duplicates". |
| C5 | low | lines 19, 206 | "not evidence that deposits are linked to cancellations by themselves" / "is linked to cancelling in itself" is confusing. The gap is a link by definition, and the adjusted check (+65.4 pp) says the link remains with the recorded characteristics held equal. What the text means is that it is not evidence of an effect of the deposit. | adjusted.csv Non Refund ame_pp 65.4, holds yes. | Reword: "this gap does not show that asking for a non-refundable deposit makes guests cancel; it mostly reflects who books on these terms." |
| C6 | low | line 206 | The proposed "fair test" of deposit terms targets Online TA bookings with lead time 31-90 days. Neither of these is a flagged segment, so the test is not tied to the Non Refund flag, and it is not in the Actions list with the other tests. | segments.csv: market_segment = Online TA and lead_time_bin = 31-90 are both "not flagged". | Either label it explicitly as a deposit-policy test outside the flagged segments, or tie it to the Non Refund flag (for example, within TA/TO bookings with lead 181-365). |
| C7 | low | line 210 | The duplicate definition, and so every "without duplicates" conclusion, uses columns that are excluded from the analysis, including outcome-recorded leakage columns (reservation_status, reservation_status_date). The report says "including columns excluded from the analysis" but does not name the outcome-recorded ones or show how the conclusions look on the analysed columns. | clean_log_dedup.json: dedup on the 32 non-personal columns. critic_recompute.json: on the 19 mapped columns, 37,181 duplicates, 82,023 rows, 28.6% cancelled, same verdicts for all 9 duplicate-sensitive segments checked. | Name the outcome-recorded columns in the definition and add one line: "dropping copies on the analysed columns alone (37,181) gives a 28.6% rate and the same duplicate-dependent flags" (after reproducing this in the pipeline). |
| C8 | medium | line 248 | The shares 62.9%, 67.0% and 53.5% are presented as "Groups-segment bookings through travel agents and tour operators". The files give only the Groups share. The joint share of Groups and TA/TO is not in any run file and is lower. | flag_overlap.csv gives market_segment = Groups only. critic_recompute.json `composition`: Groups and TA/TO = 58.5% of Non Refund, 63.9% of >365, 51.7% of 1 previous cancellation. | Drop "through travel agents and tour operators" from the sentence, or add the joint share to a pipeline file and cite it. |
| C9 | medium | line 262 | Action 3 targets "Non Refund group blocks booked through TA/TO", not the flagged bin (deposit_type = Non Refund). A "block" is not a unit the file records (no booking ID), so neither the target nor the randomisation unit can be defined from this data. | segments.csv flag is deposit_type = Non Refund (14,586); TA/TO is 93.6% of it (flag_composition.csv); data-contract section 1: no booking ID. | Target all Non Refund bookings, or state why the subset was chosen and how blocks would be identified in the reservation system before randomising. |
| C10 | low | line 262 | Action 3's measure "revenue per available room for the affected dates" is shared by treatment and control blocks that arrive on the same dates, so it cannot separate the two arms. | Design described in line 262. | Measure per block or booking: rooms released early, rooms resold, realised revenue per booked room. Use RevPAR only as a secondary, date-level outcome. |
| C11 | medium | Data used (lines 25-29), "Read this first" | The report never says how no-shows are treated. assumptions.md item 2 assumes they are already coded 1 and says "I am not sure of that coding", but this uncertainty is not in the report body and so would also be missing from "Read this first". | assumptions.md item 2; contract section 2 (`is_canceled` includes no-show). | Add one sentence to Data used ("no-shows are assumed to be coded as cancelled; not checked, since the status column is leakage") and a "Not sure" line in "Read this first". |
