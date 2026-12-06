# Critic review of results/hotels-20261206-0938-critic2-precritic

Files read: `report.md`, `mapping.json`, `mapping_suggested.json`, `assumptions.md`, `config.json`, `overall.json`, `overall_dedup.json`, `clean_log.json`, `clean_log_dedup.json`, `segments.csv`, `segments_dedup.csv`, `dedup_comparison.csv`, `hypotheses.csv`, `hypotheses_dedup.csv`, `deposit_composition.csv`, `adjusted.csv`, `validation.json`, `source_check.json`, and `docs/data-contract.md`. The source CSV was read only by `critic_recompute.py`, and only for the 19 columns mapped in `fields`. `dropped_pii` is empty.

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1-5 | Title, business question | `overall.json` business_question | OK |
| 9 | ANALYST placeholder (Read this first) | not filled until after the critic, as expected | OK (expected at this stage) |
| 13 | 37.1%, 44,194 of 119,204, CI 36.8-37.3% | `overall.json` rows / cancellations / overall_rate / CI | OK (recomputed) |
| 13 | 31,980 duplicate rows; 27.5% on 87,224 rows | `overall.json` duplicate_rows; `overall_dedup.json` rows, overall_rate | OK as copied; how duplicates are defined is not stated (C6) |
| 13 | 16,721,230 in the file's currency (assumed EUR), before resale | `overall.json` revenue_at_risk 16,721,229.62 | OK (recomputed) |
| 14 | 0 special requests: 47.8%, 11,517,948; depends on duplicates (33.3%) | `segments.csv` row 2; `segments_dedup.csv` special_requests_bin 0 | OK numbers; money not labelled with a currency (C1) |
| 14 | 181-365: 55.5%, 4,419,447, both ways (39.7%) | `segments.csv` row 3; `segments_dedup.csv` row 2 | OK; money not labelled (C1) |
| 14 | Non Refund: 99.4%, 3,598,937, both ways (94.7%) | `segments.csv` row 4; `segments_dedup.csv` row 6 | OK; money not labelled (C1) |
| 14 | 1 prev. cancellation 94.4%, >365 67.7% high-risk both ways | `segments.csv` rows 6-7; `dedup_comparison.csv` | OK |
| 15 | Theory not falsified (main), inconclusive without duplicates; H2 misses 10 pp | `overall.json`, `overall_dedup.json` theory_verdict; `hypotheses_dedup.csv` | OK |
| 15 | Adjusted check did not converge for any high-risk segment | `adjusted.csv` converged=False for all 8 high-risk | OK |
| 16 | Deposit: 99.4% vs 28.4%; median 183 days, 62.9% Groups, 93.6% TA/TO, 92.9% duplicates; not evidence for comparable guests | `deposit_composition.csv` | OK numbers and framing (not causal) |
| 17 | First action: reconfirmation test for 181+ days, random half, measures | `segments.csv` lead_time bins; `dedup_comparison.csv` | OK |
| 21 | 119,204 rows; characteristics found; missing none | `clean_log.json` rows_final; `mapping.json` fields, missing_fields | OK |
| 23-43 | Field mapping table | `mapping.json` fields | OK (copied) |
| 45-55 | Columns not used (5 leakage, 2 post-booking) | `mapping.json` excluded_leakage, excluded_post_booking | OK (copied) |
| 57-67 | Row filters 119,390 → 119,204 (0/0/4/180/1/1/0 removed) | `clean_log.json` steps | OK (recomputed step by step) |
| 61 | "read 32 non-personal columns" | `clean_log.json` load step | OK, but the 32 include excluded columns that feed the duplicate definition (C6) |
| 69-76 | Other columns: 6 unmapped columns | `mapping.json` unmapped; `mapping_suggested.json` column_types (32 columns = 19 mapped + 5 + 2 + 6) | OK |
| 80 | 37.1%, CI, 16,721,230 in the file's currency (assumed EUR) | `overall.json` | OK |
| 82 | Decision rule; 68 tested: 8 / 15 / 41 / 4 | contract section 6; `overall.json` segments_* | OK (recomputed: same counts, same flagged set) |
| 86-95 | High-risk table, 8 rows (n, rate, CI, vs overall, revenue, duplicate share, AME status, verdict without duplicates) | `segments.csv` rows 2-9; `adjusted.csv`; `dedup_comparison.csv` | OK (every cell checked; n and rates recomputed) |
| 97 | Adjusted check: logistic, HC1, associational | `adjusted.csv` (n_controls 14) | OK |
| 99 | High-risk segments "look like" TO/TA group bookings; duplicates 48.0%-92.9% for ranks 2-6 | `segments.csv` duplicate_share rows 3-7 | Numbers OK; the group-booking reading is not supported by customer_type (C3) |
| 99 | "these flags largely overlap rather than being separate findings" | `deposit_composition.csv` only shows Non Refund's composition | overstated (C2) |
| 99 | Adjusted check did not converge for any of the eight | `adjusted.csv` | OK |
| 99 | 1 previous cancellation is "the clearest customer-history signal" (94.4%; 76.2%) | `segments.csv` row 6; `segments_dedup.csv` row 5 | Numbers OK; overlap with Non Refund not mentioned (C4) |
| 107-121 | Low-risk table, 15 rows | `segments.csv` rows 10-24; `adjusted.csv`; `dedup_comparison.csv` | OK (every cell checked; n and rates recomputed); bin label 0-50 / 51-100 unclear for adr between 50 and 51 (C8) |
| 114, 119 | AME -6.1 [-8.0, -4.2] holds; +1.2 [-0.8, +3.2] does not hold | `adjusted.csv` rows 13, 17 | OK |
| 125 | Too small: Refundable 162, Aviation 235, GDS 193, Other 1 | `segments.csv` rows 66-69 | OK |
| 129 | Theory and verdict rule; H3a/H3b not independent | report's own rule | OK |
| 131-140 | Hypothesis table | `hypotheses.csv` | OK (copied) |
| 142 | Theory verdict: not falsified | `overall.json` theory_verdict; rule on line 129 | OK |
| 144 | H1 and H3b hold both ways; H2 does not (22.4%, 20.4% vs 27.5%) → inconclusive | `hypotheses_dedup.csv`; `overall_dedup.json` | OK |
| 148-152 | Deposit table | `deposit_composition.csv` (top_customer_type columns left out) | OK as copied; the left-out columns matter (C3) |
| 154 | Raw gap 99.4% vs 28.4%; 62.9% Groups, 93.6% TA/TO, 183 days, 92.9% duplicates; No Deposit 53.9% Online TA, 57 days; 1,037 Non Refund left without duplicates (94.7%) | `deposit_composition.csv`; `segments_dedup.csv` row 6 | Numbers OK; "group blocks" explanation partly at odds with customer_type (C3) |
| 158 | 31,980 (26.8%) exact copies | `overall.json` duplicate_rows, duplicate_share | OK as copied; the columns that define a duplicate are not named (C6) |
| 160-169 | Main vs without-duplicates table | `overall.json`, `overall_dedup.json` | OK |
| 171-184 | 10 of 68 verdicts change; table | `dedup_comparison.csv` (10 rows with verdict_changed=True) | OK |
| 186 | Hold either way / depend / appear only without duplicates | `dedup_comparison.csv` | OK lists; "The summary and the actions below rely on the flags that hold either way" is not accurate (C5) |
| 190 | Not causes; alternative explanation (who books); no-show coding unknown | `deposit_composition.csv`; `assumptions.md` point 1 | OK wording; same group-block reading as C3 |
| 194-198 | Limits: associational, multiple comparisons, duplicates, resale, excluded columns | n/a | OK |
| 202 | Action 1: long-lead reconfirmation, random halves, measures | high-risk both ways (`dedup_comparison.csv`) | OK |
| 203 | Action 2: guests with a previous cancellation; 94.4%, 76.2% | `segments.csv` row 6; `segments_dedup.csv` row 5 | OK numbers; target group unclear about 2+ (C7) |
| 204 | Action 3: release deadlines for agent group blocks | Non Refund (both ways), Groups (depends, labelled) | Has control and measure; rests on the group-block reading (C3) |
| 206-212 | Critic review section, ANALYST placeholder | expected at this stage | OK |
| 216 | validation passed, one currency warning | `validation.json` | OK |
| 217 | Source unchanged, SHA `7c2ae42a7353...` | `source_check.json` | OK |
| 218, 222 | report_check pending; see assumptions.md | n/a | OK |

## Part 2: recomputation

`critic_recompute.py` reads `mapping.json`, loads the 19 mapped columns, codes `is_canceled ∈ {1}` as cancelled, applies the six filters from `report.md` lines 59-67 in my own code, bins with `config.json` (right-closed edges, labels as in the report), pools levels under 100 as "Other", and applies the decision rule with Wilson 95% CIs.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows loaded | 119,390 | 119,390 | 0 | 61 |
| Removed: party missing / zero / adr invalid / adr extreme / lead time | 4 / 180 / 1 / 1 / 0 | 4 / 180 / 1 / 1 / 0 | 0 | 63-67 |
| Rows analysed | 119,204 | 119,204 | 0 | 13, 21, 80 |
| Cancellations | 44,194 | 44,194 | 0 | 13, 80 |
| Overall rate | 37.1% | 37.074% | <0.1 pp | 13, 80 |
| Overall 95% CI | 36.8% to 37.3% | 36.80% to 37.35% | <0.1 pp | 13, 80 |
| Revenue at risk | 16,721,230 | 16,721,229.62 | rounding | 13, 80 |
| Segments tested / high / low / not flagged / too small | 68 / 8 / 15 / 41 / 4 | 68 / 8 / 15 / 41 / 4 | 0 | 82 |
| Set of flagged segments | 23 listed | identical 23 | none | 88-121 |
| special_requests_bin = 0 | 70,199; 47.8% | 70,199; 47.77% | -0.03 pp | 14, 88, 182 |
| lead_time_bin = 181-365 | 21,533; 55.5% | 21,533; 55.46% | -0.04 pp | 14, 89, 133 |
| deposit_type = Non Refund | 14,586; 99.4% | 14,586; 99.36% | -0.04 pp | 14, 90, 151 |
| market_segment = Groups | 19,790; 61.1% | 19,790; 61.11% | +0.01 pp | 91, 177 |
| previous_cancellations_bin = 1 | 6,048; 94.4% | 6,048; 94.44% | +0.04 pp | 14, 92, 137 |
| lead_time_bin = >365 | 3,147; 67.7% | 3,147; 67.65% | -0.05 pp | 14, 93, 134 |
| meal = FB | 798; 59.9% | 798; 59.90% | 0.00 pp | 94, 179 |
| previous_cancellations_bin = 2+ | 431; 52.9% | 431; 52.90% | 0.00 pp | 95, 138 |
| previous_bookings_not_canceled_bin = 1 | 1,538; 5.1% | 1,538; 5.14% | +0.04 pp | 107, 139 |
| previous_bookings_not_canceled_bin = 2+ | 2,074; 5.8% | 2,074; 5.83% | +0.03 pp | 108, 140 |
| lead_time_bin = 0-7 | 19,632; 9.6% | 19,632; 9.59% | -0.01 pp | 109 |
| customer_type = Group | 574; 10.1% | 574; 10.10% | 0.00 pp | 110 |
| market_segment = Complementary | 728; 12.2% | 728; 12.23% | +0.03 pp | 111 |
| is_repeated_guest = Yes | 3,754; 14.7% | 3,754; 14.65% | -0.05 pp | 112 |
| market_segment = Direct | 12,581; 15.4% | 12,581; 15.36% | -0.04 pp | 113 |
| distribution_channel = Direct | 14,610; 17.5% | 14,610; 17.49% | -0.01 pp | 114 |
| market_segment = Corporate | 5,282; 18.8% | 5,282; 18.76% | -0.04 pp | 115 |
| special_requests_bin = 2+ | 15,825; 21.2% | 15,825; 21.16% | -0.04 pp | 116, 136 |
| adr_bin = 0-50 | 11,830; 21.3% | 11,830; 21.27% | -0.03 pp | 117 |
| special_requests_bin = 1 | 33,180; 22.0% | 33,180; 22.04% | +0.04 pp | 118, 135 |
| distribution_channel = Corporate | 6,651; 22.1% | 6,651; 22.06% | -0.04 pp | 119 |
| meal = Undefined | 1,169; 24.5% | 1,169; 24.47% | -0.03 pp | 120 |
| customer_type = Transient-Party | 25,083; 25.4% | 25,083; 25.44% | +0.04 pp | 121 |
| Duplicate rows | 31,980 | 37,181 on the 19 mapped columns only | not comparable (see C6) | 13, 158 |

All counts match exactly. All rate differences are rounding (≤ 0.05 pp). I could not check the duplicate count, because I may read only the mapped columns. On those columns 37,181 rows duplicate an earlier row, so the pipeline must have used more columns than the mapped ones to define a duplicate (C6).

Extra checks on mapped columns, used in Parts 4 and 5: 58.4% of "1 previous cancellation" bookings are Non Refund and 53.5% are Groups. Without the Non Refund ones they still cancel at 86.6% (n = 2,516). Of Non Refund bookings, 51.3% have lead time > 180 days, 88.5% are customer_type Transient and 0.0% are customer_type Group. 30.3% of bookings with lead time > 180 are Non Refund, and 46.3% of Groups are Non Refund. 204 rows have 50 < adr < 51 and fall in the bin labelled "51-100".

## Part 3: consistency

- **Segment sizes add up:** each of the 15 characteristics sums to 119,204, in both `segments.csv` and my own recomputation. OK.
- **Rates inside their CIs:** every rate in `segments.csv`, `segments_dedup.csv` and `hypotheses*.csv` lies within [ci_low, ci_high], and so does every rate printed in the report. The overall rate 37.1% lies within 36.8-37.3%. OK.
- **Same number everywhere:** 37.1%, 44,194, 119,204, 31,980, 27.5%, 87,224, 16,721,230, and each segment's rate and revenue are identical across the summary (lines 13-17), the tables, the text (lines 99, 144, 154, 186, 202-204) and the robustness section. OK.
- **Labels follow the rule:** my verdicts, from the stated rule (≥ 10 pp above or below and the CI excludes overall; n < 400 is too small), match the report's 68 verdicts and the identical flagged set. In the dedup run, H3a "too small to judge" (one bin high-risk, one too small) and the "inconclusive" theory verdict follow the rule on line 129. OK.

## Part 4: sense

- **Business question:** answered. The report names the characteristics with the highest and lowest rates and gives three tests for a revenue manager. OK.
- **Conclusions follow the verdicts:** "supported" and "not falsified" match `hypotheses.csv` and the rule on line 129. Conclusions that depend on duplicates are labelled. Line 186 says the summary and actions rest only on flags that hold either way, but they do not (C5). The interpretation in lines 99, 154, 190 and 204 goes further than the files allow: "largely overlap" (C2), and a group-block reading that the customer_type column does not support (C3).
- **Limits stated:** associational, multiple comparisons, duplicates, resale or rebooking, and excluded columns are all present (lines 194-198). The no-show coding is flagged as unknown (line 190; assumptions point 1). OK.
- **Actions:** all three are randomised tests with a control group and measures, and each is tied to a flagged segment. Action 2's target group is unclear about 2+ (C7). Action 3 rests on the group-block reading (C3).

## Part 5: checklist

1. Outcome coding: OK. `positive_values = [1]`, 44,224 positives in the raw file, overall rate 37.1%, plausible. No-show coding cannot be checked without `reservation_status` (excluded), and the report says so.
2. Leakage: OK. No mapped column is recorded at or after arrival. No segment with n ≥ 400 is at exactly 0% or 100% (the nearest is Non Refund at 99.4%, n = 14,586, which the report flags as suspicious, line 154). Nights come from weekend + week nights, not from a total-stay column.
3. Personal data: OK. `dropped_pii` is empty. No values from agent or company appear.
4. Filters: OK. Every dropped row is counted with a reason (lines 59-67), and I matched the counts exactly.
5. No claim on an excluded column: C6. The duplicate definition appears to use all 32 columns, including leakage and unmapped columns, and this is not disclosed.
6. Causal wording: OK. No causal verbs. "lower rates" (line 144) is descriptive, and "causes" appears only in "not causes" (line 190).
7. Deposit gap: OK. It is explained by who books (lines 16, 154), not as a cause. The group-block part of that explanation is C3.
8. Duplicate-dependent conclusions labelled: OK (lines 14, 15, 171-186). The overstatement on line 186 is C5.
9. H3a/H3b not double-counted: OK (line 129; the theory verdict uses H1 and H2 only).
10. Money labelled: C1 (line 14).
11. Other columns: OK. All 6 unmapped columns are listed, and the 32 file columns are fully accounted for.

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | line 14 | Revenue-at-risk amounts in the summary (11,517,948; 4,419,447; 3,598,937) have no currency label. | `mapping.json` currency = null. Contract section 7 requires "in the file's currency (assumed EUR)". | Add "in the file's currency (assumed EUR)" to the amounts in line 14. |
| C2 | medium | line 99 | "these flags largely overlap rather than being separate findings" is stronger than the files show. The deposit table describes only Non Refund's composition. | My recomputation: 30.3% of bookings with lead time > 180 are Non Refund; 46.3% of Groups are Non Refund; 51.3% of Non Refund have lead time > 180. The overlap is partial, and `adjusted.csv` did not converge. | Say "partly overlap", give the shares from a results file, and keep "I am not sure" about how far they overlap. |
| C3 | medium | lines 99, 154, 190, 204 | The reading that the high-risk bookings are agent **group** blocks (and Action 3's "group blocks") is not supported by the run's own customer_type data, which the deposit table leaves out. | `deposit_composition.csv`: Non Refund top_customer_type = Transient, 88.5%. My recomputation: 0.0% of Non Refund bookings are customer_type Group. Only market_segment says Groups (62.9%). | Show the customer_type columns. Present "group blocks" as one possible explanation, mention that customer_type points the other way, and frame Action 3 as a test of that hypothesis. |
| C4 | low | line 99 | 1 previous cancellation is called the clearest customer-history signal, but its overlap with Non Refund and Groups is not mentioned. | My recomputation: 58.4% of these bookings are Non Refund and 53.5% Groups. Without Non Refund they still cancel at 86.6% (n = 2,516), so the flag itself stands. | Add the overlap, with a results-file source, so the reader does not treat it as a separate finding. |
| C5 | low | line 186 | "The summary and the actions below rely on the flags that hold either way" is not accurate. | The summary's top-3 #1 (0 special requests) and the "not falsified" verdict depend on duplicates. Action 3 uses Groups, which depends on duplicates. All are labelled, but the sentence contradicts that. | Reword: "flags that depend on duplicates are labelled where they appear". |
| C6 | medium | lines 13, 61, 158 | The report does not say which columns define an "exact duplicate". The count implies that columns outside the mapping were used, including excluded leakage columns (e.g. `reservation_status_date`). The without-duplicates rate (27.5%) and every "depends on duplicates" conclusion rest on this definition. | On the 19 mapped columns alone, 37,181 analysed rows duplicate an earlier row, against the report's 31,980. `clean_log*.json`: "read 32 non-personal columns", then dedup. | State the columns used to define duplicates. Say that excluded columns are used only to tell identical rows apart, not as characteristics. Note how sensitive the result is to that choice. |
| C7 | low | line 203 | Action 2 targets "guests with a previous cancellation", which includes 2+. That flag depends on duplicates (26.4% without them, below the overall rate). | `dedup_comparison.csv`, previous_cancellations_bin 2+. | Restrict the test to exactly 1 previous cancellation, or say that 2+ is included and why. |
| C8 | low | lines 117 (adr bins) | The adr bin labels "0-50" / "51-100" leave values between 50 and 51 unlabelled. Those rows fall in "51-100". | My recomputation: 204 rows have 50 < adr < 51, and the counts only match with right-closed bins. | Label the bins "0-50", "50-100" (with right-closed edges), or say so in a note. |
