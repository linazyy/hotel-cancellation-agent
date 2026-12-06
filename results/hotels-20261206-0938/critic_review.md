# Critic review of results/hotels-20261206-0938

Files read: `report.md`, `mapping.json`, `assumptions.md`, `config.json`, `overall.json`, `overall_dedup.json`, `clean_log.json`, `clean_log_dedup.json`, `segments.csv`, `segments_dedup.csv`, `hypotheses.csv`, `hypotheses_dedup.csv`, `adjusted.csv`, `deposit_composition.csv`, `dedup_comparison.csv`, `validation.json`, `source_check.json`, `fig_segments.png`, and `docs/data-contract.md`. The source CSV was read only by `critic_recompute.py`, and only for the 19 columns mapped in `fields`. `dropped_pii` is empty.

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 5 | Business question | overall.json `business_question` | OK |
| 9 | ANALYST placeholder (Read this first) | expected at this stage | OK (pending) |
| 13 | 37.1%, 44,194 of 119,204, CI 36.8-37.3% | overall.json `overall_rate`, `cancellations`, `rows`, `overall_ci_*` | OK |
| 13 | 31,980 duplicate rows; 27.5% on 87,224 rows | overall.json `duplicate_rows`; overall_dedup.json `overall_rate`, `rows` | OK |
| 13 | 16,721,230 in the file's currency (assumed EUR) | overall.json `revenue_at_risk` 16,721,229.62 | OK |
| 14 | 0 requests 47.8%, 11,517,948; 33.3% without duplicates, not flagged | segments.csv row 2; dedup_comparison.csv row 9 | OK numbers; amounts carry no currency label (C3) |
| 14 | 181-365 55.5%, 4,419,447; 39.7% without | segments.csv row 3; hypotheses_dedup.csv H1 | OK (C3 label) |
| 14 | Non Refund 99.4%, 3,598,937; 94.7% without | segments.csv row 4; dedup_comparison.csv row 32 | OK (C3 label) |
| 14 | 1 prev. cancellation 94.4%, >365 67.7%, high-risk both ways | segments.csv rows 6-7; dedup_comparison.csv rows 48, 69 | OK |
| 15 | Theory not falsified; inconclusive without duplicates; H2 misses 10 pp | overall.json, overall_dedup.json `theory_verdict`; hypotheses_dedup.csv H2 (-5.1, -7.2 pp) | OK |
| 15 | Adjusted check did not converge for any high-risk segment | adjusted.csv rows 2-9 `converged=False` | OK |
| 16 | 99.4% vs 28.4%; median 183 d, 62.9% Groups, 93.6% TA/TO, 92.9% duplicates | deposit_composition.csv rows 2-3 | OK numbers; framing as group bookings omits customer_type (C2) |
| 16 | "not evidence that deposits are associated with cancelling for comparable guests" | deposit_composition.csv | OK (not causal) |
| 17 | First action: reconfirmation for 181+ days, random half, measures | segments.csv, dedup_comparison.csv lead_time bins | OK |
| 21 | 119,204 rows; characteristics listed; missing: none | clean_log.json `rows_final`; mapping.json `fields`, `missing_fields` | OK |
| 23-43 | Field mapping table | mapping.json `fields` | OK (copied, all 19 checked) |
| 45-55 | Columns not used, with reasons | mapping.json `excluded_leakage`, `excluded_post_booking` | OK (copied) |
| 57-67 | Row filters 119,390 -> 119,204 | clean_log.json; recomputed identically | OK |
| 61 | "read 32 non-personal columns" | clean_log.json step `load` | OK; duplicate definition over these 32 columns not explained (C6) |
| 69-76 | Other columns in your data (6) | mapping.json `unmapped` | OK |
| 80 | 37.1%, 44,194 of 119,204, CI; 16,721,230 (assumed EUR) | overall.json | OK |
| 82 | Decision rule; 68 tested: 8 / 15 / 41 / 4 | config.json; overall.json `segments_*`; data-contract section 6 | OK |
| 86-95 | High-risk table (8 rows) | segments.csv rows 2-9; adjusted.csv rows 2-9; dedup_comparison.csv | OK (all cells checked) |
| 97 | "logistic regression, HC1 errors" | no run file records the model or its errors | not in the files (C4) |
| 99 | "Most of the high-risk segments look like bookings made through tour operators and travel agents for groups, far ahead of arrival" | only deposit_composition.csv gives composition, and only by deposit type | unsupported claim (C1) |
| 99 | Duplicate share 48.0% to 92.9% for ranks 2-6 | segments.csv rows 3-7 `duplicate_share` (48.0, 92.9, 75.1, 76.8, 82.1) | OK |
| 99 | "which is what several rooms on one group booking would look like" | no file | unsupported claim (C1) |
| 99 | Non Refund 62.9% Groups, 93.6% TA/TO, median 183 d | deposit_composition.csv row 3 | OK numbers (C2) |
| 99 | 1 prev. cancellation 94.4%; 76.2% without duplicates | segments.csv row 6; dedup_comparison.csv row 69 | OK |
| 101 | Figure | fig_segments.png: 8 red, 15 blue bars matching segments.csv | OK |
| 105-121 | Low-risk table (15 rows) | segments.csv rows 10-24; adjusted.csv rows 10-24; dedup_comparison.csv | OK (all cells checked; AMEs on lines 114 and 119 match adjusted.csv) |
| 125 | Too small: Refundable 162, Aviation 235, GDS 193, Other 1 | segments.csv rows 66-69 | OK |
| 129 | Theory rule; H3a/H3b not independent | overall.json `theory_verdict` | OK |
| 131-140 | Hypothesis table | hypotheses.csv rows 2-9 | OK (copied) |
| 142 | Theory verdict: not falsified | overall.json `theory_verdict` | OK |
| 144 | H1 and H3b hold both ways; H2 22.4% and 20.4% vs 27.5%; becomes inconclusive | hypotheses_dedup.csv; overall_dedup.json | OK |
| 148-152 | Deposit table | deposit_composition.csv | OK numbers, but the `top_customer_type` and `top_customer_type_share` columns are dropped (C2) |
| 154 | Gap 99.4% vs 28.4%; 62.9% Groups, 93.6% TA/TO, 183 d, 92.9% duplicates | deposit_composition.csv | OK numbers |
| 154 | "No Deposit bookings are mostly individual Online TA bookings (53.9%)" | deposit_composition.csv row 2 (Online TA 53.9%); "individual" not shown in the report's table | unsupported claim (C2) |
| 154 | 1,037 Non Refund rows without duplicates (94.7%) | dedup_comparison.csv row 32 | OK |
| 154 | Randomised deposit test | n/a | OK |
| 158 | 31,980 (26.8%) exact copies | overall.json `duplicate_rows`, `duplicate_share` | OK (C6 on which columns define a copy) |
| 160-169 | Robustness table | overall.json, overall_dedup.json, hypotheses*.csv | OK |
| 171 | 10 of 68 verdicts change | dedup_comparison.csv `verdict_changed` (10 True) | OK |
| 173-184 | Changed-verdict table | dedup_comparison.csv rows 2-11 | OK (copied) |
| 186 | Hold either way / depend / appear only without duplicates | dedup_comparison.csv | OK |
| 186 | "The summary and the actions below rely on the flags that hold either way" | report lines 14 and 204 use 0 requests and Groups, which depend on duplicates | unclear (C5) |
| 190 | Not causes; alternative explanation (agents and group blocks) "see the deposit table" | deposit_composition.csv covers deposit types only, not long-lead or Groups rows | unsupported claim (C1) |
| 190 | No-show coding unknown | assumptions.md point 1 | OK |
| 194-198 | Limits: associational, multiple comparisons, duplicates, revenue, excluded columns | n/a | OK; cancel-and-rebook by the same guest is not covered (C7) |
| 202 | Action 1 (long lead time) | segments.csv rows 3, 7; dedup_comparison.csv | OK: tied to a flag, random control, measures |
| 203 | Action 2: 94.4%, 76.2% without duplicates | segments.csv row 6; dedup_comparison.csv row 69 | OK: tied to a flag, random control, measures |
| 204 | Action 3 (Non Refund and Groups; Groups depends on duplicates) | segments.csv rows 4-5; dedup_comparison.csv | OK: tied to flags, random control, measures |
| 208-212 | Critic review placeholder | expected at this stage | OK (pending) |
| 216 | validation passed, one currency warning | validation.json | OK |
| 217 | Source unchanged, SHA `7c2ae42a7353...` | source_check.json | OK |
| 218 | report_check pending | n/a | OK |

## Part 2: recomputation

`critic_recompute.py` reads `mapping.json`, loads only the 19 mapped columns, codes `is_canceled in [1]` as cancelled and applies the filters in its own code. Bins follow `config.json` (right-closed), levels under 100 are pooled into "Other", and CIs are Wilson 95%. Output: `critic_recompute.json`.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Filters: missing party / party 0 / adr <0 / adr >5000 / lead time | 4 / 180 / 1 / 1 / 0 | 4 / 180 / 1 / 1 / 0 | 0 | 63-67 |
| Rows analysed | 119,204 | 119,204 | 0 | 13, 21, 80 |
| Cancellations | 44,194 | 44,194 | 0 | 13, 80 |
| Overall rate (CI) | 37.1% (36.8-37.3) | 37.07% (36.80-37.35) | 0 | 13, 80 |
| Revenue at risk, total | 16,721,230 | 16,721,229.62 | 0 | 13, 80 |
| Segments tested; H / L / not / small | 68; 8/15/41/4 | 68; 8/15/41/4 | 0 | 82 |
| special_requests_bin = 0 | 70,199; 47.8%; 11,517,948 | 70,199; 47.77%; 11,517,947.67 | 0 | 14, 88 |
| lead_time_bin = 181-365 | 21,533; 55.5%; 4,419,447 | 21,533; 55.46%; 4,419,447.23 | 0 | 14, 89 |
| deposit_type = Non Refund | 14,586; 99.4%; 3,598,937 | 14,586; 99.36%; 3,598,937.03 | 0 | 14, 90 |
| market_segment = Groups | 19,790; 61.1%; 2,800,544 | 19,790; 61.11%; 2,800,543.98 | 0 | 91 |
| previous_cancellations_bin = 1 | 6,048; 94.4%; 1,289,955 | 6,048; 94.44%; 1,289,954.66 | 0 | 92 |
| lead_time_bin = >365 | 3,147; 67.7%; 355,836 | 3,147; 67.65%; 355,835.77 | 0 | 93 |
| meal = FB | 798; 59.9%; 177,990 | 798; 59.90%; 177,990.29 | 0 | 94 |
| previous_cancellations_bin = 2+ | 431; 52.9%; 52,089 | 431; 52.90%; 52,089.22 | 0 | 95 |
| previous_bookings_not_canceled_bin = 1 | 1,538; 5.1% | 1,538; 5.14% | 0 | 107 |
| previous_bookings_not_canceled_bin = 2+ | 2,074; 5.8% | 2,074; 5.83% | 0 | 108 |
| lead_time_bin = 0-7 | 19,632; 9.6% | 19,632; 9.59% | 0 | 109 |
| customer_type = Group | 574; 10.1% | 574; 10.10% | 0 | 110 |
| market_segment = Complementary | 728; 12.2% | 728; 12.23% | 0 | 111 |
| is_repeated_guest = Yes | 3,754; 14.7% | 3,754; 14.65% | 0 | 112 |
| market_segment = Direct | 12,581; 15.4% | 12,581; 15.36% | 0 | 113 |
| distribution_channel = Direct | 14,610; 17.5% | 14,610; 17.49% | 0 | 114 |
| market_segment = Corporate | 5,282; 18.8% | 5,282; 18.76% | 0 | 115 |
| special_requests_bin = 2+ | 15,825; 21.2% | 15,825; 21.16% | 0 | 116 |
| adr_bin = 0-50 | 11,830; 21.3% | 11,830; 21.27% | 0 | 117 |
| special_requests_bin = 1 | 33,180; 22.0% | 33,180; 22.04% | 0 | 118 |
| distribution_channel = Corporate | 6,651; 22.1% | 6,651; 22.06% | 0 | 119 |
| meal = Undefined | 1,169; 24.5% | 1,169; 24.47% | 0 | 120 |
| customer_type = Transient-Party | 25,083; 25.4% | 25,083; 25.44% | 0 | 121 |
| Too small: Refundable / Aviation / GDS / Other | 162 / 235 / 193 / 1 | 162 / 235 / 193 / 1 | 0 | 125 |

Every count matches exactly and every rate is within 0.1 pp. The recomputed CIs and revenue-at-risk figures also match `segments.csv`. Not recomputed: duplicate shares and the run without duplicates. They need all 32 columns, and I may read only the mapped ones.

## Part 3: consistency

- **Segment sizes:** for each of the 15 characteristics, the sizes in `segments.csv` and `segments_dedup.csv` add up to 119,204 and 87,224. My own level counts confirm this.
- **Rates inside CIs:** every rate in `segments.csv` and `segments_dedup.csv`, and both overall rates, lie inside their own CI.
- **Same number everywhere:** the overall rate, the counts, the dedup rates (33.3%, 39.7%, 94.7%, 76.2%, 27.5%), the deposit figures and the revenue figures are identical in the summary, tables, text and actions. The "Read this first" section is not filled yet.
- **Labels and decision rule:** applying the stated rule (at least 10 pp from overall, CI clear of overall, n of at least 400) to `segments.csv` and `segments_dedup.csv` reproduces every verdict, with no mismatch.

## Part 4: sense

- **Business question:** answered. It names the linked characteristics and gives actions.
- **Verdicts and conclusions:** they follow the tables. The theory verdict follows the stated rule in both runs. H2 failing without duplicates is correctly turned into "inconclusive".
- **Limits:** associational, multiple comparisons, duplicates, resale and excluded columns are stated. A guest who cancels and rebooks is not mentioned (C7).
- **Narrative overreach:** the explanation that most high-risk flags are tour-operator group bookings made far ahead goes beyond the tables shown (C1). It also leaves out the deposit-composition field that cuts against it (C2).
- **Actions:** each of the three is tied to flagged segments, uses a random control half and names measures. The dependence on duplicates is labelled for Groups.

## Part 5: checklist

1. **Outcome coding:** OK. The positive value is 1, 44,224 raw positives give 37.1% after filters, and the rate is plausible. Whether no-shows are coded as 1 cannot be checked from the mapped columns; the report says so (line 190, assumptions point 1).
2. **Leakage:** OK. No segment with n of at least 400 has a rate of exactly 0% or 100% (recomputed; the only 0% segment is distribution_channel = Other, n = 1). Nights are the sum of booked weekend and week nights, not a total-stay column. Observation, not an issue: Non Refund (99.4%) and 1 previous cancellation (94.4%) are near-deterministic, with 93% and 77% duplicate rows. The report already treats the Non Refund label as uncertain.
3. **Personal data:** OK. `dropped_pii` is empty, and no agent or company ID values appear.
4. **Filters:** OK. Every dropped row is counted with a reason, and the counts were reproduced.
5. **Excluded columns:** OK for the findings. The duplicate definition probably spans all 32 columns read, including excluded ones, and the report does not say so (C6).
6. **Causal wording:** OK. No causal verbs; "lower" on line 144 is descriptive.
7. **Deposit gap:** OK in principle. It is explained by who books each deposit type, not as a cause. The composition shown is selective (C2).
8. **Duplicate dependence:** OK. Every changed flag and the theory verdict are labelled. One sentence on line 186 is inaccurate (C5).
9. **H3a and H3b:** OK. They are stated as not independent and are not used in the theory verdict.
10. **Currency:** C3. Line 14 gives amounts with no currency label; elsewhere amounts are labelled "assumed EUR".
11. **Other columns:** OK. All 6 unmapped columns are listed (19 mapped + 7 excluded + 6 unmapped = 32).

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | lines 99, 190 | The report says most high-risk segments "look like bookings made through tour operators and travel agents for groups, far ahead of arrival", and that duplicates are "what several rooms on one group booking would look like". Line 190 says long-lead and Groups bookings "come largely from tour operators and travel agents booking groups (see the deposit table)". No run file supports this for the lead-time, Groups, previous-cancellation, 0-requests or meal FB segments. | `deposit_composition.csv` describes deposit types only. No file gives channel or segment composition for the lead-time bins or the other flagged segments. | Limit the claim to Non Refund, where the table supports it, or add a composition table for the other flagged segments. Mark the group-block reading of duplicates as a hypothesis. |
| C2 | medium | lines 148-154 (also 16, 99) | The deposit table drops the `top_customer_type` columns from `deposit_composition.csv`. Those columns show that Non Refund bookings are 88.5% customer_type **Transient**, which weakens the "group bookings / group blocks" story; customer_type = Group is itself low-risk (10.1%, line 110). Line 154 also calls No Deposit bookings "individual", which the table shown does not support. | `deposit_composition.csv` row 3: `top_customer_type = Transient`, share 0.885. Row 2: Transient 0.733. `segments.csv` row 23: customer_type Group 10.1%. | Restore the customer-type columns in the table. State that Non Refund is mostly Groups by market segment but mostly Transient by customer type, and soften "group bookings" accordingly. |
| C3 | medium | line 14 | Revenue-at-risk amounts (11,517,948; 4,419,447; 3,598,937) have no currency label. | `validation.json` warns that the currency is null. Other lines use "in the file's currency (assumed EUR)". | Add "(file's currency, assumed EUR)" to line 14. |
| C4 | low | line 97 | "logistic regression, HC1 errors" is not recorded in any run file. | `adjusted.csv` has AMEs, SEs, `converged` and `n_controls` but no model or variance specification. | Record the model specification in a results file, or drop the detail. |
| C5 | low | line 186 | The text says "The summary and the actions below rely on the flags that hold either way". But the summary's top segment (0 special requests, line 14) and Action 3 (Groups, line 204) depend on duplicates. Both are labelled where they appear, so the sentence is inaccurate rather than misleading. | `dedup_comparison.csv` rows 4 and 9. | Reword to "...rely mainly on flags that hold either way; where they do not, this is labelled". |
| C6 | low | lines 13, 61, 158 | "Exact duplicate" is not defined. The rows appear to be compared on all 32 columns read, including excluded leakage and post-booking columns. Rows that are the same booking but differ only in, for example, `reservation_status_date` would not count as duplicates. | `clean_log_dedup.json`: the dedup step follows a load of "32 non-personal columns". 119,204 - 87,224 = 31,980. | State which columns define a duplicate, and that excluded columns take part only in that check. |
| C7 | low | lines 192-198 | The Limits section covers resale but not guests who cancel and rebook (for example to get a lower rate). These would count as cancellations and as revenue at risk even though the stay is kept. | Line 197 covers only "rooms that were resold". | Add one limit line on cancel-and-rebook. |
