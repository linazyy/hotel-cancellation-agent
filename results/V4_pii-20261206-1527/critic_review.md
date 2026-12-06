# Critic review of results/V4_pii-20261206-1527

Files read: every file in the run folder except `report_draft.md` and `report_precritic.md` (earlier copies of the report), plus `docs/data-contract.md`. The source CSV was read only by `critic_recompute.py`, only the 19 columns mapped in `fields` (plus the header line, for column names only). `guest_name` and `guest_email` were never read.

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1 | Title, source file `V4_pii.csv` | mapping.json `source_file` | OK |
| 5 | Business question | overall.json `business_question` | OK |
| 9 | "Read this first" placeholder | n/a | unclear: not filled yet. This is expected at this stage, but it must carry the two "I am not sure" points (C1) |
| 13 | 36.9% of 19,973, CI 36.3% to 37.6%, 2,787,121 (assumed EUR), 30.3% without duplicates | overall.json `overall_rate`, `rows`, `overall_ci_*`, `revenue_at_risk`; overall_dedup.json `overall_rate` | OK (recomputed) |
| 14 | Ranking is by money at stake, not by risk | segments.csv `rank_revenue_at_risk` | OK |
| 15 | 0 special requests: 47.6%, 1,914,062, depends on duplicates | segments.csv row `special_requests_bin,0`; dedup_comparison.csv (not flagged) | OK (recomputed) |
| 16 | lead 181-365: 55.3%, 747,661, holds, +8.5 pp | segments.csv; dedup_comparison.csv; adjusted.csv `ame_pp` 8.45 | OK (recomputed) |
| 17 | Non Refund: 99.4%, 581,911, +66.2 pp, 72.7% duplicates | segments.csv; adjusted.csv 66.21; `duplicate_share` 0.7267 | OK (recomputed) |
| 18 | Theory not falsified, inconclusive without duplicates | overall.json / overall_dedup.json `theory_verdict` | OK |
| 19 | Deposit trap: 99.4% vs 28.3%, 62.8% Groups, median 186 days | deposit_composition.csv | numbers OK; **overstated** (C2): the adjusted check that holds these characteristics equal still shows +66.2 pp; customer type that points the other way is left out (C3) |
| 20 | First action: lead time 181-365 | segments.csv, adjusted.csv | OK |
| 24 | 19,973 rows; characteristics found; "Missing from this file: nights" | overall.json; mapping.json `missing_fields` | rows OK; **unclear** (C4): nights *is* analysed (derived, `nights_bin`) |
| 26-46 | Field mapping table | mapping.json `fields` | OK (copy) |
| 48-60 | Columns not used | mapping.json `excluded_leakage`, `excluded_post_booking`, `dropped_pii` | OK (copy) |
| 62-72 | Row filters: 26 zero-guest rows, 1 negative adr, 32 non-personal columns | clean_log.json | OK (recomputed: same counts by the same reasons) |
| 74-81 | Other columns in your data (6) | mapping.json `unmapped`; file header (34 columns) | OK: critic found exactly these 6 columns neither mapped nor excluded |
| 85 | 7,379 of 19,973; CI; 2,787,121 | overall.json | OK (recomputed) |
| 87 | Decision rule; 67 tested: 6 / 10 / 41 / 10 | overall.json; config.json; contract section 6 | OK (counted in segments.csv) |
| 91-98 | High-risk table | segments.csv rows 2-7; adjusted.csv rows 2-7; dedup_comparison.csv | OK (all six rows checked cell by cell; n, rate, CI, revenue recomputed) |
| 100 | Rank is not a risk ranking | n/a | OK |
| 102 | 16 of 16 fits converged; merged control levels | adjusted.csv `converged` (16 x True), `status` ok, `merged_controls` | OK; method note C5 (2+ previous cancellations merged into 0) |
| 104-113 | Who books the high-risk segments | flag_composition.csv rows 2-7 | OK (copy, all cells checked) |
| 115-135 | Overlap pairs >= 25% | flag_overlap.csv | OK: all 17 pairs >= 25% are listed, none extra |
| 137 | Overlap shares 99.9 / 91.4 / 88.1; Groups 62.8 / 53.2 / 66.2; TA/TO 78.1-95.9; Transient 88.0; Groups -0.2 pp [-2.6, +2.2] | flag_overlap.csv; flag_composition.csv; adjusted.csv | numbers OK; "Almost all ... TA/TO (78.1% to 95.9%)" **overstated** (C6); tour-operator reading labelled "not checked", OK |
| 139 | Figure | fig_segments.png | OK (16 flagged segments, CIs, overall line) |
| 143-154 | Low-risk table | segments.csv rows 8-17; adjusted.csv rows 8-17; dedup_comparison.csv | OK (all ten rows checked; n, rate, CI, revenue recomputed) |
| 156 | Four converged checks that do not hold | adjusted.csv `holds_when_adjusted` = no | OK (all four listed) |
| 160 | Too small to judge (10) | segments.csv rows 59-68 | OK |
| 164 | Hypothesis and theory rules; H3a/H3b not independent | n/a | OK |
| 166-175 | Hypothesis table | hypotheses.csv | OK (copy) |
| 177 | Theory verdict: not falsified | overall.json `theory_verdict` | OK, follows the stated rule (H1 and H2 supported) |
| 179 | Fragile without duplicates; >365 falls to 237; H2 not supported | hypotheses_dedup.csv; overall_dedup.json | OK |
| 183-187 | Deposit composition table | deposit_composition.csv | OK (copy) |
| 189 | Gap explained by who books; 62.8%, 93.7%, 186, 54.0%, 57, 88.0% vs 73.4%, 72.7% vs 7.6%; "I am not sure" these are ordinary bookings | deposit_composition.csv; adjusted.csv | numbers OK; **overstated** (C2): "It is not evidence of that, because the two deposit types are booked by different customers" while the adjusted check shows the recorded differences do not account for the gap |
| 193 | 3,094 copies (15.5%); 3,623 on analysed columns | overall.json `duplicate_rows`, `duplicate_share`, `duplicate_rows_on_analysed_columns` | OK (critic recomputed 3,623 on the analysed columns) |
| 195-204 | Main vs no-duplicates side by side | overall.json; overall_dedup.json; hypotheses_dedup.csv | OK (5/8/43/11 recounted from dedup_comparison.csv) |
| 206 | "7 of 68 segment verdicts change" | dedup_comparison.csv (68 rows, 7 `verdict_changed`) | numbers OK; **unclear** (C7): 68 here vs 67 tested everywhere else |
| 208-216 | Changed verdicts table | dedup_comparison.csv rows 2-8 | OK (copy); "nan" shown as a verdict, **unclear** (C8) |
| 218 | What depends on duplicates | dedup_comparison.csv; hypotheses_dedup.csv | OK |
| 220 | What holds either way | dedup_comparison.csv; adjusted.csv | OK (all eight have the same flag and `holds` = yes) |
| 222 | Same flag, adjusted check does not hold | adjusted.csv | OK |
| 224 | Summary rests mainly on robust flags, one exception | n/a | OK |
| 228 | Associational; same bookers; block-booking reading unchecked | flag_overlap.csv | OK (hedged) |
| 232-236 | Limits | n/a | OK (associational, multiple comparisons, duplicates, rebooking) |
| 240 | Action 1: lead 181-365, randomised, control, measures | segments.csv; adjusted.csv | OK |
| 241 | Action 2: 1 previous cancellation, 95.0%, +59.2 pp, 59.0% Non Refund | segments.csv; adjusted.csv; flag_overlap.csv | numbers OK; **unsupported** (C9): the record doubt raised for Non Refund applies here too but is not mentioned |
| 242 | Action 3: Non Refund, 99.4%, 72.7% duplicates, check then test on blocks | segments.csv | numbers OK; test population is "new blocks", not the flagged segment (C10) |
| 246-250 | Critic review placeholder | n/a | expected at this stage |
| 254 | validation passed, one warning | validation.json | OK |
| 255 | source unchanged | source_check.json `unchanged` true | OK |
| 256 | report_check note | n/a | OK |
| 260 | No-show coding uncertain | assumptions.md item 2 | OK |

## Part 2: recomputation

`critic_recompute.py` reads the 19 mapped columns, codes `is_canceled` in [1] as cancelled, applies the filters by reason (outcome missing, party missing, party = 0, adr missing/negative, adr > 5000, lead time missing/negative), bins as in config.json and the report, pools categorical levels with n < 100 into "Other", and uses Wilson 95% CIs.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows removed: 0 guests | 26 | 26 | 0 | 69 |
| Rows removed: adr negative | 1 | 1 | 0 | 70 |
| Rows analysed | 19,973 | 19,973 | 0 | 13, 24, 85 |
| Cancellations | 7,379 | 7,379 | 0 | 85 |
| Overall rate (CI) | 36.9% (36.3-37.6) | 36.94% (36.28-37.62) | 0.00 pp | 13, 85 |
| Revenue at risk | 2,787,121 | 2,787,121.09 | 0 | 13, 85 |
| special_requests_bin = 0 | 11,668; 47.6% | 11,668; 47.63% | 0 | 15, 93 |
| lead_time_bin = 181-365 | 3,589; 55.3% | 3,589; 55.34% | 0 | 16, 94 |
| deposit_type = Non Refund | 2,430; 99.4% | 2,430; 99.38% | 0 | 17, 95 |
| market_segment = Groups | 3,295; 60.2% | 3,295; 60.15% | 0 | 96 |
| previous_cancellations_bin = 1 | 1,007; 95.0% | 1,007; 95.03% | 0 | 97, 241 |
| lead_time_bin = >365 | 536; 65.5% | 536; 65.49% | 0 | 98 |
| lead_time_bin = 0-7 | 3,257; 9.4% | 3,257; 9.43% | 0 | 145 |
| is_repeated_guest = Yes | 634; 14.5% | 634; 14.51% | 0 | 146 |
| market_segment = Direct | 2,153; 15.5% | 2,153; 15.51% | 0 | 147 |
| distribution_channel = Direct | 2,496; 17.3% | 2,496; 17.31% | 0 | 148 |
| market_segment = Corporate | 880; 20.0% | 880; 20.00% | 0 | 149 |
| adr_bin = 0-50 | 1,999; 20.8% | 1,999; 20.76% | 0 | 150 |
| special_requests_bin = 2+ | 2,639; 21.3% | 2,639; 21.33% | 0 | 151 |
| special_requests_bin = 1 | 5,666; 22.2% | 5,666; 22.22% | 0 | 152 |
| distribution_channel = Corporate | 1,107; 22.7% | 1,107; 22.67% | 0 | 153 |
| customer_type = Transient-Party | 4,198; 25.0% | 4,198; 24.96% | 0 | 154 |
| Duplicates on analysed columns | 3,623 | 3,623 | 0 | 193 |

Segment revenue at risk, CIs, gaps vs overall and the high-risk / low-risk verdict also match for all 16 segments (see `critic_recompute.json`). No count differs and no rate differs by more than 0.1 pp. The 3,094 whole-row duplicates could not be recomputed, because the critic may not read the unmapped and excluded columns.

## Part 3: consistency

- **Segment sizes add up:** in segments.csv every characteristic (lead time, adr, nights, party size, special requests, previous cancellations, previous bookings not cancelled, repeated guest, deposit, market segment, channel, customer type, meal, hotel, arrival month) sums to 19,973. The critic's own counts for 13 of them also sum to 19,973.
- **Rates inside their CIs:** every row in segments.csv, hypotheses.csv and the report tables lies inside its own CI.
- **Same number everywhere:** 36.9%, 19,973, 2,787,121, the top-3 rates and revenues, +8.5 / +66.2 / +59.2 pp, 72.7%, 62.8%, 186 days and 95.0% are identical in the summary, tables and text. The one mismatch in kind is 67 segments (lines 87, 233) vs 68 verdicts (line 206) (C7).
- **Labels follow the rule:** recomputed with rate >= overall + 10 pp and CI low > overall (mirror for low-risk), n >= 400. All 16 flags match. No segment in segments.csv with n >= 400 and a gap of at least 10 pp is left unflagged.

## Part 4: sense

- **Business question:** answered. The report names the characteristics with the highest rates and gives three tests.
- **Verdicts:** H1 and H2 are supported on all rows, so "not falsified" follows the stated rule; without duplicates "inconclusive" also follows. No "supported" contradicts a table.
- **Limits:** associational, multiple comparisons, duplicates and rebooking are all stated (lines 232-236).
- **Actions:** each has randomisation, a control and measures. Action 1 targets exactly 181-365. Action 2 targets exactly 1 previous cancellation and excludes 2+. But it does not carry the record-quality doubt that the report raises for the overlapping Non Refund rows (C9). Action 3's test population is "new blocks", not the flagged Non Refund bin (C10).
- **What the method failed to deliver:** adjusted.csv has 16 of 16 fits converged, all `status` ok, so nothing is hidden. Four converged checks do not hold: Groups, distribution channel Corporate, market segment Corporate and repeated guest Yes. Each is stated next to its flag (table rows 96, 146, 149, 153, line 156), and none is listed as holding "either way" (line 222). No converged check reverses sign in a way that matters (dist. Corporate is +1.2 pp, CI includes 0).
- **Box vs body:** "Read this first" is not filled yet. The body has two "I am not sure" points, so the box needs two "Not sure" lines: no-show coding (line 260) and whether Non Refund rows are ordinary bookings (line 189) (C1).
- **Ranking:** read correctly (lines 14, 100).
- **Explanations cite shares:** yes, from flag_composition.csv, flag_overlap.csv and deposit_composition.csv. In the body, customer type is given as the column that points the other way (lines 137, 189). The summary line 19 leaves it out (C3). The main weakness: the deposit gap is explained by "different customers", but the adjusted check holds market segment, channel, customer type and lead time equal and still leaves +66.2 pp. So the cited shares do not explain the gap (C2).

## Part 5: checklist

1. Outcome coding: OK. `positive_values` [1] gives 37.0% before filters (validation.json 7,390 of 20,000) and 36.9% after. Whether no-shows are counted cannot be checked without `reservation_status`, and this is disclosed (line 260; carried into the box by C1).
2. Leakage: OK. No segment with n >= 400 has a rate of exactly 0% or 100% (critic check over all levels it could form; segments.csv also). Non Refund at 99.4% is close but not exact, and is discussed (line 189). Nights are booked nights (weekend + week). Only 0.07% of cancelled rows have 0 nights against 1.0% of others, so this is not a total-stay column.
3. Personal data: OK. No `@` anywhere in the run folder; `guest_name` / `guest_email` appear only as column names; mapping_suggested.json lists no values for them.
4. Filters: OK. 27 dropped rows, each with a reason, reproduced exactly.
5. No claim relies on an excluded column: OK. The block-booking reading is labelled unchecked. The duplicate definition uses excluded columns only to identify rows, and this is disclosed (line 193) with a sensitivity count.
6. Causal wording: OK. No "drives / raises / lowers / causes". "Average marginal effect" is the technical term, and line 102 states it is associational.
7. Deposit gap: not presented as a cause, but the composition explanation is overstated (C2).
8. Duplicate dependence labelled: OK (lines 15, 18, 179, 218).
9. H3a / H3b not independent: OK (line 164).
10. Money labelled: OK ("in the file's currency (assumed EUR)" everywhere money appears).
11. Other columns: OK. All 6 columns that are neither mapped nor excluded are listed (34 columns in the file).

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | low | line 9 | "Read this first" is still a placeholder. The body has two distinct "I am not sure" points that must each get a "Not sure" line there. | line 260 (no-shows may not be coded as cancelled); line 189 (Non Refund rows may be room blocks, not guest bookings) | When filling the box, add one "Not sure" line for each of these two points, saying what to check. |
| C2 | medium | lines 19, 189 | The deposit gap is explained by "different customers" (62.8% Groups, median lead time 186 days). But the adjusted check, which holds market segment, channel, customer type and lead time equal, still leaves +66.2 pp. So the cited composition shares do not account for the gap. The text claims more for them than the run shows. | adjusted.csv `deposit_type = Non Refund`: raw gap vs rest 71.1 pp, AME 66.2 pp [64.8, 67.6]; adjusted.csv `market_segment = Groups` AME -0.2 pp | Say that the recorded differences in who books (segment, channel, lead time) explain only a small part of the gap (71.1 to 66.2 pp). The rest is unexplained by the recorded columns and may come from how the rows are recorded (72.7% duplicates). Keep "not evidence that a deposit policy changes cancellations". |
| C3 | low | line 19 | The summary's "who books it" explanation leaves out the columns that point the other way. Both deposit types are mostly Transient customers and mostly TA/TO. | deposit_composition.csv: Transient 88.0% vs 73.4%; TA/TO 93.7% vs 80.2% | Add "both are mostly Transient customers (88.0% and 73.4%)" to the summary line, as in line 189. |
| C4 | low | line 24 | "Missing from this file: nights" reads as if stay length is not analysed. In fact `nights` is derived from weekend + week nights and `nights_bin` is analysed. | segments.csv `nights_bin` rows; assumptions.md item 3 | Write "nights: no single column, derived as weekend + week nights". |
| C5 | low | line 102 | In the adjusted model, previous_cancellations_bin = 2+ (54.3% cancelled) is merged into 0 (33.8% cancelled), the most common level, instead of the nearer level 1. This blurs the reference group for the previous-cancellation control. | adjusted.csv `merged_controls`; segments.csv `previous_cancellations_bin` rows | State this choice as a limitation of the adjusted check, or merge 2+ into 1 and rerun. |
| C6 | medium | line 137 | "Almost all of them come through the TA/TO channel (78.1% to 95.9%)" is overstated for the largest segment. 78.1% is not "almost all", and 0 special requests holds 58% of all analysed rows. | flag_composition.csv `special_requests_bin = 0` TA/TO 0.781 | Write "mostly through TA/TO (78.1% to 95.9%)". |
| C7 | low | line 206 | "7 of 68 segment verdicts" conflicts with "67 segments tested" (lines 87, 199, 233). No reason is given for the difference. | dedup_comparison.csv has 68 rows because meal = FB and meal = Other appear only in one run each | Say "67 segments in each run; 68 rows because meal = FB is pooled into Other without duplicates". |
| C8 | low | lines 211-212 | The table shows "nan" as a verdict, which a manager cannot read. | dedup_comparison.csv empty `verdict_dedup` / `verdict_main` | Replace "nan" with "not a segment in this run". |
| C9 | medium | line 241 | Action 2 goes straight to a test on guests with 1 previous cancellation. This segment shares the record doubt that the report raises for Non Refund (line 189, action 3: "check the records first"), but action 2 does not mention it. | flag_overlap.csv: 59.0% Non Refund, 53.2% Groups; segments.csv `duplicate_share` 56.2%; dedup_comparison.csv n falls from 1,007 to 441 | Add the same record check before action 2, or note that over half the segment is duplicate, Non Refund, Groups rows. |
| C10 | low | line 242 | Action 3's test targets "new blocks" (release-date clause), not the flagged segment deposit_type = Non Refund, and it depends on an unchecked reading. | segments.csv flagged bin is `deposit_type = Non Refund`; line 137 "possible reading, not checked" | State that the test applies only if the record check confirms Non Refund rows are blocks. Define the population as Non Refund block bookings, so it maps to the flagged bin. |
