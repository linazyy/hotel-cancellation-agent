# Critic review of results/smoke-20261206-1152

Files read: every file in the run folder (report.md, mapping.json, assumptions.md, config.json, validation.json, clean_log.json, clean_log_dedup.json, overall.json, overall_dedup.json, segments.csv, segments_dedup.csv, hypotheses.csv, hypotheses_dedup.csv, dedup_comparison.csv, adjusted.csv, flag_composition.csv, flag_overlap.csv, deposit_composition.csv, source_check.json, fig_segments.png) and `docs/data-contract.md`. The source CSV was read only by `critic_recompute.py`, only the 19 columns mapped in `fields` (plus the header row, with no values, to check that every column is accounted for). `dropped_pii` is empty.

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1-5 | Title, business question | overall.json `business_question` | OK |
| 9 | Read this first (placeholder) | (filled after the critic) | OK at this stage (expected gap) |
| 13 | 37.3%, 186 of 499, CI 33.1%-41.6%, 67,891 (assumed EUR) | overall.json `overall_rate`, `cancellations`, `rows`, `overall_ci_*`, `revenue_at_risk` 67890.98 | OK (recomputed) |
| 14 | No high-risk segment; 39 of 43 too small | overall.json `segments_high_risk`=0, `segments_too_small`=39, `segments_tested`=43 | OK |
| 15 | Theory verdict inconclusive; every hypothesis bin too small | overall.json `theory_verdict`; hypotheses.csv (all bins n < 400) | OK |
| 16 | No Deposit low-risk 27.2% vs 37.3%; 68 Non Refund all cancelled; depends on duplicates; adjusted check did not converge | segments.csv row 2; deposit_composition.csv row 3; dedup_comparison.csv row 2; adjusted.csv `converged`=False | OK |
| 17 | First step: more data, check Non Refund; no conclusion holds both ways and is actionable | dedup_comparison.csv; overall_dedup.json | OK |
| 21 | 499 rows; characteristics found; "Missing from this file: nights" | clean_log.json `rows_final`; mapping.json `missing_fields` | unclear (see C4): nights is derived and analysed (nights_bin) |
| 23-25 | arrival_month not analysable, every level < 100 | overall.json `characteristics_not_analysable`; recomputed: largest month August, 65 | OK |
| 27-47 | Mapping table | mapping.json `fields` | OK (copied, all 19 rows checked) |
| 49-59 | Columns not used (5 leakage, 2 post-booking) | mapping.json `excluded_leakage`, `excluded_post_booking` | OK |
| 63-71 | Row filters table | clean_log.json `steps` | OK (recomputed: only party_zero removes 1 row) |
| 73-80 | Other columns in your data (6) | mapping.json `unmapped` | OK (header has 32 columns: 19 mapped + 7 excluded + 6 unmapped, none left out) |
| 84 | 37.3%, 186/499, CI, 67,891 | overall.json | OK |
| 86 | Decision rule; 43 tested: 0 / 1 / 3 / 39 | config.json; overall.json; contract section 6 | OK (recomputed) |
| 90 | No segment is flagged high-risk | segments.csv `verdict` | OK |
| 92 | Adjusted check 0 of 1 converged; "It holds every other characteristic equal"; list of 18 merged control levels | adjusted.csv `converged`, `status`, `merged_controls` | 0 of 1 and all 18 merges (n and rates) OK; "holds every other characteristic equal" **overstated** (C1) |
| 94 | No Deposit composition 54.9% Online TA, 77.7% TA/TO, 73.3% Transient, median 66 d; Non Refund 95.6% TA/TO, 85.3% Transient, 201 d | flag_composition.csv row 2; deposit_composition.csv rows 2-3 | numbers OK; "channel and customer type do not separate the two groups; their median lead time does" **overstated / leaves out market segment** (C2) |
| 96 | Figure | fig_segments.png: one blue bar, No Deposit 27.2%, CI 23.2-31.6, dashed line at 37.3 | OK |
| 100-102 | Low-risk table: 430, 27.2%, 23.2%-31.6%, -10.1 pp, 52,197, 0.0%, not estimable, not flagged | segments.csv row 2; adjusted.csv; dedup_comparison.csv | OK (recomputed) |
| 106 | Too-small list, 39 segments with n | segments.csv rows 6-44 | OK (all 39 n checked) |
| 110 | Theory and theory-verdict rule; H3a/H3b not independent | (rule statement) | OK |
| 112-121 | Hypotheses table | hypotheses.csv | OK (copied, spot-checked all 8 rows) |
| 123 | Theory verdict inconclusive | overall.json | OK |
| 125 | Largest bin 131; H1 58.6% / 71.4%; H2 20.6% / 19.4%; H3a 93.3% vs 0.0% (n 1) | hypotheses.csv | OK; described as a pattern to re-check, not a result |
| 129-133 | Deposit composition table | deposit_composition.csv | OK (copied) |
| 135 | 100.0% vs 27.2% not causal; 201 vs 66 days; 100% "Other" market segment; "Channel and customer type are similar"; "I am not sure" about the 100% | deposit_composition.csv | numbers OK; "similar" **overstated** (C2); "I am not sure" stated |
| 139 | 2 of 499 (0.4%) exact copies; 3 on analysed columns | overall.json `duplicate_rows`, `duplicate_share`, `duplicate_rows_on_analysed_columns` | OK (3 recomputed; the full-row 2 needs unmapped columns, which the critic may not read; consistent with clean_log_dedup.json 500 -> 498) |
| 141-150 | Main vs no-duplicate table: 499/497, 37.3%/37.0%, 0/1/3/39 vs 0/0/4/39, H results, verdicts | overall.json; overall_dedup.json; hypotheses_dedup.csv | OK |
| 152-156 | 1 of 43 verdicts change: No Deposit low-risk -> not flagged, 27.2% both | dedup_comparison.csv | OK |
| 158 | Depends on duplicates; overall falls to 37.0% so gap < 10 pp; holds either way list | segments_dedup.csv row 5 (diff -9.81 pp); overall_dedup.json | OK |
| 162 | Links not causes; lead time 66 vs 201 d; "which characteristics go with high cancellation rates in this hotel"; "I am not sure" about outcome coding | deposit_composition.csv; validation.json `outcome_values` | numbers OK; "in this hotel" **unclear** (C3): the file has two hotels |
| 166 | "the adjusted check holds the other recorded characteristics equal" | adjusted.csv | **overstated** (C1) |
| 167-170 | Multiple comparisons, duplicates, rebooking, excluded columns | (limits) | OK |
| 174-177 | Actions: (1) more data, check Non Refund records (labelled checks, not tests); (2) randomised test on No Deposit, control, 3 measures, currency label | segments.csv; deposit_composition.csv | OK: targets exactly the flagged bin, has control and measures, labelled as depending on duplicates |
| 179-185 | Critic review section (placeholder) | (filled after the critic) | OK at this stage |
| 189 | validation passed, 1 warning (currency), 1 row removed | validation.json | OK |
| 190 | SHA-256 `dcfd726b2575...` unchanged | source_check.json | OK |
| 191 | report_check run after the critic | (not yet run in final form) | OK |

## Part 2: recomputation

`critic_recompute.py` reads `mapping.json`, the 19 mapped columns of `data/derived/variants/smoke.csv`, codes `is_canceled` in `positive_values` [1] as cancelled, applies the contract filters in my own code (outcome missing, party missing, party = 0, adr missing/negative, adr > 5000, lead time missing/negative), bins with `config.json` edges and pools categorical levels under 100 into "Other". Output: `critic_recompute.json`.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows read | 500 | 500 | 0 | 65 |
| Rows removed, party_zero | 1 | 1 | 0 | 68 |
| Rows removed, other filters | 0 each | 0 each | 0 | 66-71 |
| Rows analysed | 499 | 499 | 0 | 13, 21, 84 |
| Cancellations | 186 | 186 | 0 | 13, 84 |
| Overall rate | 37.3% | 37.27% | < 0.1 pp | 13, 84 |
| Overall 95% CI (Wilson) | 33.1% to 41.6% | 33.14% to 41.60% | < 0.1 pp | 13, 84 |
| Revenue at risk, total | 67,891 | 67,890.98 | 0 | 13, 84 |
| Segments tested / high / low / not flagged / too small | 43 / 0 / 1 / 3 / 39 | 43 / 0 / 1 / 3 / 39 | 0 | 86 |
| High-risk segments | none | none | 0 | 14, 90 |
| deposit_type = No Deposit, bookings | 430 | 430 | 0 | 102 |
| deposit_type = No Deposit, rate | 27.2% | 27.21% | < 0.1 pp | 102 |
| deposit_type = No Deposit, CI | 23.2% to 31.6% | 23.22% to 31.60% | < 0.1 pp | 102 |
| deposit_type = No Deposit, vs overall | -10.1 pp | -10.07 pp | < 0.1 pp | 102 |
| deposit_type = No Deposit, revenue at risk | 52,197 | 52,197.43 | 0 | 102 |
| Non Refund bookings / rate / median lead time | 68 / 100.0% / 201 | 68 / 100.0% / 201 | 0 | 16, 132, 135 |
| No Deposit Online TA / TA/TO / Transient shares | 54.9% / 77.7% / 73.3% | 54.88% / 77.67% / 73.26% | < 0.1 pp | 94, 131 |
| Duplicates on analysed columns | 3 | 3 | 0 | 139 |
| arrival_month, largest level | < 100 | 65 (August) | consistent | 25 |

No count differs and no rate differs by more than 0.1 pp. Also recomputed (not in the report): the 68 Non Refund bookings are 43 Groups, 24 Offline TA/TO and 1 Corporate in the raw `market_segment`; none is Online TA.

## Part 3: consistency

- **Segment sizes add up:** every characteristic sums to 499 (recomputed for all 15, including the single-level arrival_month; segments.csv sums match: e.g. deposit 430 + 69, hotel 323 + 176, lead time 78+66+133+109+99+14). OK.
- **Rates inside CIs:** every row of segments.csv, segments_dedup.csv and hypotheses.csv has `ci_low` <= `rate` <= `ci_high` (the 100% and 0% rows sit on their bounds). OK.
- **Same number everywhere:** 37.3%, 186/499, CI, 67,891, 27.2%, 430, 68, 201 vs 66 days, 0 of 1 converged, 39 of 43 are identical in summary, body, tables and figure. OK.
- **Labels follow the rule:** No Deposit: -10.07 pp <= -10 and CI upper 31.6% < 37.3%, n 430 >= 400, so low-risk; the 3 not-flagged segments are within 10 pp; all n < 400 are "too small". Without duplicates, -9.81 pp, so not flagged. OK.

## Part 4: sense

- **Business question:** answered honestly: no characteristic can be confirmed as high-risk at this sample size; the manager is told to get more data and check the Non Refund records. OK.
- **Conclusions follow the verdicts:** no "supported" anywhere; theory verdict "inconclusive" follows the stated rule (H1 and H2 both too small). OK.
- **Limits stated:** associational, multiple comparisons, duplicates, rebooking (lines 166-170). OK.
- **Actions:** action 2 targets exactly the flagged bin (No Deposit), has a randomised control, and names three measures; action 1 is correctly labelled as a check, not a test. OK.
- **What the method failed to deliver:** adjusted.csv has 1 check, `converged` = False, `status` = "did not converge". The report says "0 of 1" in lines 16, 92, 94, 102, 158; nothing is hidden. No converged check exists, so none can be misreported as holding. But the description of what the adjusted check does is stronger than what it could do here (C1): 18 control levels were merged, so lead time was cut to two groups (0-7, 8-30, 31-90, 181-365 and >365 merged together, against 91-180), and previous cancellations, previous bookings and repeat guest each collapsed to a single level.
- **Box vs body:** "Read this first" is not filled yet (expected). When it is filled it needs a "Not sure" line for each of the two "I am not sure" points in the body: the 100% Non Refund rate (line 135) and the outcome coding / no-shows (line 162).
- **Ranking:** no ranked segment; line 94 does not present any segment as riskiest. OK.
- **Explanations cite a share:** line 94 cites flag_composition.csv and deposit_composition.csv. But it leaves out the column that points the other way: market segment fully separates the groups (54.9% Online TA among No Deposit, 0% among Non Refund, which are 100% "Other"). It also calls channel and customer type non-separating although the shares differ by 17.9 pp and 12.0 pp (C2).

## Part 5: checklist

1. Outcome coding: OK. Values 0/1, `positive_values` [1], overall 37.3% is plausible. No-show inclusion cannot be checked without `reservation_status` (excluded); the report says "I am not sure" (line 162).
2. Leakage: OK. No mapped column is recorded at or after arrival. No segment with n >= 400 has 0% or 100%. deposit_type = Other is 100% but n = 69 (below the rule), and the report flags it as unexplained. Nights are derived from booked weekend + week nights, not a total-stay column.
3. Personal data: OK. `dropped_pii` is empty; the 32 header names include no personal-data name; no personal value appears.
4. Filters: OK. Every step is in clean_log.json with a reason; the recomputation matches (500 -> 499, 1 zero-guest row).
5. No claim relies on an excluded column: OK.
6. Causal wording: OK. The only hits are "average marginal effect" (the model's technical name) and "reduce this" (about the decision rule).
7. Deposit gap: OK. Explained by who books each type and explicitly not causal, but see C2 on how the composition is described.
8. Duplicate dependence: OK. The No Deposit flag is labelled as depending on duplicates in lines 16, 17, 102, 158, 177.
9. H3a/H3b: OK. Stated as one idea, not independent evidence (line 110).
10. Money labels: OK. "in the file's currency (assumed EUR)" everywhere money appears.
11. Other columns: OK. All 6 unmapped columns are listed; the header has no unaccounted column.

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | lines 92, 166 | Overstated: the adjusted check is described as holding "every other characteristic equal" / "the other recorded characteristics equal". In this run it produced no result, and to try to fit it 18 control levels were merged. That collapses lead time to two groups (rates from 6.4% to 71.4% pooled into 31-90), and previous cancellations, previous bookings and repeat guest to one level each. So it could not have held lead time (the alternative explanation the report names) equal. | adjusted.csv `converged`=False, `merged_controls` (18 merges), `n_controls`=10 | Say that the model held only coarse versions of the other characteristics equal (name lead time) and that in this run it gave no result; in Limits, say "would hold ... equal, if it converged". |
| C2 | medium | lines 94, 135 | Overstated composition, and a column that points the other way is left out. Line 94 says channel and customer type "do not separate the two groups; their median lead time does", and line 135 calls them "similar". But the TA/TO share is 77.7% vs 95.6% (+17.9 pp) and the Transient share is 73.3% vs 85.3% (+12.0 pp). Market segment separates the groups completely: 54.9% Online TA among No Deposit vs none among Non Refund (100% "Other"). Line 94 leaves market segment out. | deposit_composition.csv rows 2-3; flag_composition.csv row 2; critic_recompute.json `deposit_composition`: Non Refund = 43 Groups, 24 Offline TA/TO, 1 Corporate, 0 Online TA | In line 94, name market segment as a second separator with its shares; replace "do not separate" / "similar" with the shares and "same leading level, higher share"; optionally report the raw market-segment mix of Non Refund (mostly Groups) from a run file. |
| C3 | low | line 162 | Unclear: "which characteristics go with high cancellation rates in this hotel". The file has two hotels (City Hotel 323, Resort Hotel 176). | segments.csv rows 12-13 | Write "in these two hotels" or "in this file". |
| C4 | low | line 21 | Unclear: "Missing from this file: nights", although nights is derived from weekend + week nights and analysed as nights_bin (and used for revenue at risk). The "Characteristics found" list also includes stay and party fields (weekend_nights, week_nights, adults, children, babies) that are not segment characteristics. | mapping.json `missing_fields`; assumptions.md item 4; segments.csv nights_bin rows | Say "nights: no total-stay column; derived as weekend + week nights", and list stay/party fields separately from characteristics. |
