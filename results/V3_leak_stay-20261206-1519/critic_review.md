# Critic review of results/V3_leak_stay-20261206-1519

Files read: `report.md`, `mapping.json`, `assumptions.md`, `config.json`, `segments.csv`, `adjusted.csv`, `flag_composition.csv`, `flag_overlap.csv`, `deposit_composition.csv`, `hypotheses.csv`, `hypotheses_dedup.csv`, `overall.json`, `overall_dedup.json`, `clean_log.json`, `clean_log_dedup.json`, `dedup_comparison.csv`, `validation.json`, `source_check.json`, and `docs/data-contract.md`. The source CSV was read only by `critic_recompute.py`, and only the 19 columns mapped in `fields` (`dropped_pii` is empty).

## Part 1: line by line

| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1-5 | Title, business question | overall.json `business_question` | OK |
| 9 | "Read this first" placeholder | n/a (filled after the critic) | OK at this stage (see Part 4) |
| 13 | 36.9%, 7,379 of 19,973, CI 36.3-37.6; 3,094 duplicates; 30.3% without | overall.json `overall_rate`, `cancellations`, `rows`, CI, `duplicate_rows`; overall_dedup.json `overall_rate` | OK |
| 14 | Ranked by revenue at risk, "not a ranking of riskiness" | segments.csv `rank_revenue_at_risk` | OK |
| 15 | 0 special requests: 47.6%, 1,914,062; not flagged without duplicates | segments.csv row 2; dedup_comparison.csv row 6 | OK |
| 16 | 181-365: 55.3%, 747,661; holds with and without duplicates; +8.5 pp | segments.csv row 3; dedup_comparison.csv row 42; adjusted.csv row 3 | OK |
| 17 | Non Refund: 99.4%, 581,911, +66.2 pp, 72.7% duplicates, "I am not sure" | segments.csv row 4; adjusted.csv row 4 | OK as numbers; the adjusted check is near-separated (C3) |
| 18 | Theory verdict not falsified; inconclusive without duplicates | overall.json, overall_dedup.json `theory_verdict` | OK |
| 19 | Deposit trap: 99.4% vs 28.3%, 62.8% Groups, median 186 vs 57, "since they are booked by a different mix" | deposit_composition.csv rows 2-3 | numbers OK; **overstated** (C1) |
| 20 | First action: reconfirmation for 181-365 | segments.csv, adjusted.csv, dedup_comparison.csv | OK |
| 24 | 19,973 rows; 18 characteristics; missing none | clean_log.json `rows_final`; mapping.json `missing_fields` | OK |
| 26-46 | Mapping table | mapping.json `fields` | OK (copied, all 19 checked) |
| 50-59 | Columns not used (6 leakage, 2 post-booking) | mapping.json `excluded_leakage`, `excluded_post_booking` | OK |
| 63-71 | Row filters 20,000 -> 19,973 (26 party zero, 1 adr) | clean_log.json `steps` | OK; line 70 money unlabelled (C2) |
| 73-80 | Other columns: 6 unmapped columns | mapping.json `unmapped` | OK (19 + 6 + 2 + 6 = 33 = columns loaded, clean_log.json) |
| 84 | 36.9%, 7,379 of 19,973, CI; revenue 2,787,121 | overall.json `revenue_at_risk` | OK |
| 86 | Decision rule; 67 tested: 6 / 10 / 41 / 10 | overall.json `segments_*`; data-contract section 6 | OK |
| 92-97 | High-risk table (n, rate, CI, vs overall, revenue, dup share, AME, dedup verdict) | segments.csv rows 2-7; adjusted.csv rows 2-7; dedup_comparison.csv | OK (every cell checked) |
| 99 | Rank is not riskiness | segments.csv | OK |
| 101 | 16 of 16 fits converged; merged control levels with n and rates | adjusted.csv `converged`, `merged_controls` | OK |
| 107-112 | Who books the high-risk segments | flag_composition.csv rows 2-7 | OK (every cell checked) |
| 118-134 | Overlap pairs >= 25% | flag_overlap.csv | OK (17 pairs, none missing, none extra) |
| 136 | 99.9%, 91.4%, 88.1%, 62.8%, 66.2%; TA/TO 78.1-95.9%; 88.0% Transient; 54.3% Transient-Party; Groups -0.2 pp does not hold; 5 others hold; ranking not riskiness | flag_overlap.csv, flag_composition.csv, adjusted.csv | OK |
| 144-153 | Low-risk table | segments.csv rows 8-17; adjusted.csv rows 8-17; dedup_comparison.csv | OK (every cell checked) |
| 155 | Four converged checks that do not hold | adjusted.csv `holds_when_adjusted` | OK |
| 159 | Too small: 10 segments with n | segments.csv rows 59-68 | OK |
| 163 | Theory rule; H3a/H3b one idea | hypotheses.csv | OK |
| 167-174 | Hypotheses table | hypotheses.csv | OK |
| 176 | Theory verdict not falsified | overall.json; rule on line 163 | OK (H1 and H2 supported) |
| 178 | Without duplicates H1 too small (>365 n 237), H2 not supported; H3a/H3b n 81, 260, 332 | hypotheses_dedup.csv; hypotheses.csv | OK |
| 184-186 | Deposit table | deposit_composition.csv | OK |
| 188 | Gap not evidence a deposit makes guests cancel; 62.8% vs 54.0%; 186 vs 57; 72.7% vs 7.6%; 88.0% Transient; +66.2 pp; "unrecorded ones (agent or company)"; "I am not sure" | deposit_composition.csv; adjusted.csv row 4 | numbers OK; "unrecorded" **unclear** (C4); adjusted check near-separated (C3) |
| 192 | 3,094 (15.5%) copies; 3,623 on analysed columns | overall.json `duplicate_rows`, `duplicate_share`, `duplicate_rows_on_analysed_columns` | OK (3,623 recomputed) |
| 196-203 | Side-by-side table | overall.json, overall_dedup.json | OK |
| 205 | "7 of 68 segment verdicts change" | dedup_comparison.csv (68 rows, 7 `verdict_changed`) | OK as a number; **unclear** next to "67 segments tested" (C5) |
| 209-215 | Changed verdicts | dedup_comparison.csv rows 2-8 | OK; "nan" cells **unclear** (C6) |
| 217 | Depend on duplicates; party 4+ high-risk only without (41.2%); "I am not sure" | dedup_comparison.csv; adjusted.csv (no party_size row) | OK |
| 219 | Hold either way and adjusted: 3 high, 5 low | dedup_comparison.csv; adjusted.csv | OK (all eight have same verdict and `holds_when_adjusted = yes`; no other segment qualifies) |
| 221 | Same verdict, adjusted does not hold: Groups, mkt Corporate, ch Corporate, repeated | dedup_comparison.csv; adjusted.csv | OK |
| 223 | Exceptions: 0 special requests (summary 1, action 3), theory verdict | report lines 15, 18, 241 | OK |
| 227 | Associational; 99.9%, 62.8%; agent/company not analysed; length_of_stay "I am not sure" | flag_overlap.csv; mapping.json | OK |
| 231-235 | Limits | n/a | OK (associational, multiple comparisons, duplicates, rebooking) |
| 239 | Action 1: 55.3%, +8.5 pp; randomised, control, measures | segments.csv; adjusted.csv | OK |
| 240 | Action 2: 95.0%, +59.2 pp; 59.0% Non Refund | segments.csv; adjusted.csv; flag_overlap.csv row 23 | OK |
| 241 | Action 3: 47.6%; depends on duplicates | segments.csv; dedup_comparison.csv | OK |
| 253 | Validation passed; one warning; 26 and 1 rows | validation.json | OK |
| 254 | Source unchanged, SHA c96f3b5f6ce4... | source_check.json | OK |
| 255-259 | report_check, assumptions pointer | n/a | OK |

## Part 2: recomputation

`critic_recompute.py` reads only the 19 mapped columns, codes `is_canceled` in [1] as cancelled, applies the six filters in its own code, bins lead time, adr and counts from `config.json`, pools categories under 100 into "Other", and uses Wilson 95% intervals. Output: `critic_recompute.json`.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows after filters | 19,973 | 19,973 | 0 | 24, 84 |
| Filters (party zero / adr invalid / others) | 26 / 1 / 0 | 26 / 1 / 0 | 0 | 68-71 |
| Cancellations | 7,379 | 7,379 | 0 | 13, 84 |
| Overall rate (CI) | 36.9% (36.3-37.6) | 36.94% (36.28-37.62) | 0.0 pp | 13, 84 |
| Revenue at risk, total | 2,787,121 | 2,787,121.09 | 0 | 84 |
| special_requests_bin = 0 | 11,668; 47.6% | 11,668; 47.63% | 0 | 15, 92 |
| lead_time_bin = 181-365 | 3,589; 55.3% | 3,589; 55.34% | 0 | 16, 93 |
| deposit_type = Non Refund | 2,430; 99.4% | 2,430; 99.38% | 0 | 17, 94 |
| market_segment = Groups | 3,295; 60.2% | 3,295; 60.15% | 0 | 95 |
| previous_cancellations_bin = 1 | 1,007; 95.0% | 1,007; 95.03% | 0 | 96 |
| lead_time_bin = >365 | 536; 65.5% | 536; 65.49% | 0 | 97 |
| lead_time_bin = 0-7 | 3,257; 9.4% | 3,257; 9.43% | 0 | 144 |
| is_repeated_guest = Yes | 634; 14.5% | 634; 14.51% | 0 | 145 |
| market_segment = Direct | 2,153; 15.5% | 2,153; 15.51% | 0 | 146 |
| distribution_channel = Direct | 2,496; 17.3% | 2,496; 17.31% | 0 | 147 |
| market_segment = Corporate | 880; 20.0% | 880; 20.00% | 0 | 148 |
| adr_bin = 0-50 | 1,999; 20.8% | 1,999; 20.76% | 0 | 149 |
| special_requests_bin = 2+ | 2,639; 21.3% | 2,639; 21.33% | 0 | 150 |
| special_requests_bin = 1 | 5,666; 22.2% | 5,666; 22.22% | 0 | 151 |
| distribution_channel = Corporate | 1,107; 22.7% | 1,107; 22.67% | 0 | 152 |
| customer_type = Transient-Party | 4,198; 25.0% | 4,198; 24.96% | 0 | 153 |
| Segment revenues (all 16) | as in tables | identical to the cent | 0 | 92-97, 144-153 |
| Segments tested; high / low / not flagged / too small | 67; 6 / 10 / 41 / 10 | 67; 6 / 10 / 41 / 10 | 0 | 86 |
| Duplicates on analysed columns | 3,623 | 3,623 | 0 | 192 |
| Leakage suspects (0% or 100%, n >= 400) | none named | none | n/a | n/a |

Every count matches exactly and every rate is within 0.01 pp. The full-row duplicate count (3,094) and the dedup run could not be recomputed, because they use unmapped and excluded columns that the critic may not read.

## Part 3: consistency

- **Segment sizes add up:** every one of the 15 characteristics sums to 19,973, in segments.csv (checked by hand) and in the recomputation.
- **Rates inside their CI:** all 67 rows of segments.csv and all 16 report rows: yes.
- **Same number everywhere:** 36.9% / 7,379 / 19,973 (lines 13, 84, 196), 3,094 (13, 192), the top-3 figures (15-17 vs 92-94), +8.5 / +66.2 / +59.2 pp (16, 17, 239, 240), 62.8% / 186 vs 57 (19, 109, 185, 188), 99.9% (118, 136, 227): all identical. "Read this first" is still a placeholder, so there is nothing to compare yet.
- **Labels follow the rule:** recomputed verdicts with the stated rule (>= 10 pp, Wilson CI excludes overall, n >= 400) give the same 6 high-risk and 10 low-risk segments.
- 67 segments tested vs "7 of 68" on line 205: different denominators, see C5.

## Part 4: sense

- **Business question:** answered (characteristics linked to high rates, ranked by money, plus three tests for a revenue manager).
- **Conclusions follow the verdicts:** H1 and H2 supported, so "not falsified" follows the rule on line 163; the dependence on duplicates is stated on lines 18, 178, 203, 217.
- **Limits:** associational, multiple comparisons, duplicates and rebooking are all stated (lines 231-234).
- **Actions:** each targets exactly one flagged bin (181-365; previous cancellations = 1, with 2+ explicitly excluded; 0 special requests), is randomised with a control half and named measures, and action 3 carries the duplicate caveat.
- **What the method failed to deliver:** adjusted.csv has 16 rows, all `converged = True`, `status = ok`, which matches "16 of 16" on line 101. Four converged checks do not hold: Groups (high-risk, -0.2 pp), market Corporate, channel Corporate (point estimate reverses sign, +1.2 pp) and repeated guests. Each is stated in its table cell, on line 155 and on line 221, and none is listed as holding "either way" (line 219). One caveat that is missing: the Non Refund fit is near-separated (C3).
- **Box vs body:** "Read this first" is not filled yet (expected at this stage). It must get a "**Not sure:**" line for each distinct "I am not sure" in the body: (a) how the file records Non Refund cancellations (lines 17, 188); (b) whether duplicate rows are separate rooms or repeated records (line 217); (c) whether `length_of_stay` is the booked or the actual stay (line 227).
- **Ranking read correctly:** lines 14, 99 and 136 say that revenue at risk grows with size and name Non Refund and 1 previous cancellation as the highest rates. OK.
- **Explanations cite a share:** line 136 and line 188 cite flag_overlap.csv, flag_composition.csv and deposit_composition.csv, and both give the customer-type column that points the other way. The summary line 19 does not (C1).
- **Leakage (the point of this variant):** `length_of_stay` is excluded as possible leakage (lines 57, 227; assumptions item 3), and nights come from booked weekend and week nights. All four nights bins have rates of 34.4% to 38.7% (segments.csv), with no segment near 0%, so the stay columns that are used show no sign of outcome leakage.

## Part 5: checklist

1. Outcome coding: OK (`positive_values = [1]`; two values; 36.9% is plausible; assumptions item 1 says no-shows are included, which the critic cannot verify without reading the excluded `reservation_status`).
2. Leakage: OK (`length_of_stay` and the contract's list are excluded; no segment with n >= 400 is at exactly 0% or 100%; Non Refund at 99.4% is near total, and the report itself flags it as unexplained). See C3 for the adjusted check.
3. Personal data: OK (`dropped_pii` is empty; no agent or company value appears in the report).
4. Filters: OK (each drop is counted with a reason; recomputed exactly).
5. No claim relies on an excluded column: OK (agent and company are only named as a possible, unchecked explanation; the duplicate definition uses excluded columns only for matching, and says so on line 192). Wording: C4.
6. Causal wording: OK (no "drives", "raises" or "lowers"; "makes" appears only in negations).
7. Deposit gap: OK in the body (line 188); the summary is overstated (C1).
8. Duplicate-dependent conclusions labelled: OK (lines 15, 18, 178, 217, 223, 241).
9. H3a and H3b not counted as independent: OK (line 163; neither enters the verdict).
10. Money labels: OK except line 70 (C2).
11. Other columns: OK (all 6 unmapped columns listed; 19 + 6 + 2 + 6 = 33).

## Issues

| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | line 19 | The summary says the Non Refund vs No Deposit gap is not evidence of a deposit effect "since they are booked by a different mix of customers". That presents the mix as the explanation. The body (line 188) says the adjusted check still holds at +66.2 pp, so the recorded mix does not explain the gap away. The summary also leaves out the customer-type column that points the other way (88.0% Transient) and the 72.7% duplicate share. | adjusted.csv row 4 (`ame_pp` 66.21, holds yes); deposit_composition.csv row 3 (`top_customer_type_share` 0.880, `duplicate_share` 0.727); report line 188 | Rephrase: the groups differ (62.8% Groups, median lead time 186 vs 57, 72.7% duplicate rows, though 88.0% Transient by customer type), the gap remains after adjusting for the recorded characteristics, and it is unexplained (how cancellations are recorded is unknown), not a deposit effect. |
| C2 | low | line 70 | "adr above 5000 per night" has no currency label. | config.json `adr_max`; mapping.json `currency: null` | Write "above 5000 per night in the file's currency (assumed EUR)". |
| C3 | low | lines 17, 94, 188, 219 | The Non Refund adjusted check (+66.2 pp [64.8, 67.6]) comes from a segment with only 15 non-cancelled bookings out of 2,430. That is near-complete separation in a logit, so the AME and its narrow CI may be unreliable. The report uses "holds in the adjusted check" for this flag without that caveat. | segments.csv row 4 (2,415 of 2,430 cancelled); adjusted.csv row 4 (`p_value` 0.0, `ame_se_pp` 0.71) | Add next to the flag: the direction is clear, but the size of the adjusted estimate is fragile because nearly every booking in the segment cancelled. |
| C4 | low | line 188 | "unrecorded ones (the agent or company that made the booking, not analysed here)": agent and company are recorded in the file (lines 79-80). They are unanalysed, not unrecorded. | mapping.json `unmapped`; report lines 79-80, 227 | Write "characteristics not analysed here (the agent or company columns) or not recorded at all". |
| C5 | low | line 205 | "7 of 68 segment verdicts" sits next to "67 segments tested" (lines 86, 198) and does not say why the counts differ: 68 is the union of both runs' segments (meal = FB exists only in the main run, meal = Other only without duplicates). | dedup_comparison.csv (68 rows); overall.json `segments_tested` 67 | Say "7 of the 68 segments that appear in either run". |
| C6 | low | lines 210-211 | The verdict cells show "nan" for segments that do not exist in one of the runs. | dedup_comparison.csv rows 3-4 | Replace "nan" with "not a segment (pooled into Other)" or "absent". |
