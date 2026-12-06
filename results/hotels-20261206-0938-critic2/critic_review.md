# Critic review of results/hotels-20261206-0938-critic2

Files read: everything in RUN except `fig_segments.png`, `report_draft.md` and `mapping_suggested.json` (not needed), plus `docs/data-contract.md`. I read the source CSV only through `critic_recompute.py`, using only the 19 columns mapped in `mapping.json` `fields` (`dropped_pii` is empty).

## Part 1: line by line
| Line | Text (short) | Source | Verdict |
|---|---|---|---|
| 1-5 | Title, business question | overall.json `business_question` | OK |
| 9 | "The critic raised 7 points: 6 accepted and fixed, 1 rejected, 0 still uncertain" | no `critic_review.md` in RUN (report_check: "critic_review.md not found") | not in the files (C1) |
| 13 | 37.1%, 44,194 of 119,204, CI 36.8-37.3% | overall.json rows/cancellations/overall_rate/ci | OK |
| 13 | 31,980 duplicate rows; 27.5% on 87,224 rows | overall.json duplicate_rows; overall_dedup.json rows/overall_rate | OK |
| 13 | 16,721,230 revenue at risk, assumed EUR | overall.json revenue_at_risk 16,721,229.62 | OK |
| 14 | 0 requests 47.8%, 11,517,948; 33.3% without dups, not flagged | segments.csv row 2; dedup_comparison.csv row 9 | OK |
| 14 | lead 181-365 55.5%, 4,419,447; 39.7% without | segments.csv row 3; dedup_comparison.csv row 44 | OK |
| 14 | Non Refund 99.4%, 3,598,937; 94.7% without | segments.csv row 4; dedup_comparison.csv row 32 | OK |
| 14 | 1 previous cancellation 94.4%, >365 67.7%, high-risk both ways | segments.csv rows 6-7; dedup_comparison.csv rows 48, 69 | OK |
| 15 | Theory not falsified; inconclusive without dups; H2 below 10 pp | overall.json / overall_dedup.json theory_verdict; hypotheses_dedup.csv rows 4-5 (-5.1, -7.2 pp) | OK |
| 15 | Adjusted check did not converge for any high-risk segment | adjusted.csv rows 2-9 `converged=False` | OK |
| 16 | 99.4% vs 28.4%; median 183 days; 62.9% Groups; 93.6% TA/TO; 88.5% Transient; 92.9% duplicates | deposit_composition.csv rows 2-3 | OK |
| 17 | First action for 181+ days, holds with and without dups | dedup_comparison.csv rows 44, 48 | OK |
| 21 | 119,204 rows; 18 characteristics; missing: none | clean_log.json rows_final; mapping.json fields, missing_fields | OK |
| 23-43 | Field mapping table | mapping.json `fields` | OK (copied, all 19 checked) |
| 45-55 | Columns not used, with reasons | mapping.json excluded_leakage / excluded_post_booking | OK (copied) |
| 57-67 | Row filter table | clean_log.json steps | OK (all counts recomputed) |
| 66 | "adr above 5000 per night (data error)" | clean_log.json; config.json adr_max | money not labelled with currency (C7) |
| 69-76 | Other columns in your data | mapping.json unmapped (6) | OK |
| 80 | 37.1%, 44,194 of 119,204, CI; 16,721,230 | overall.json | OK |
| 82 | Decision rule; 68 tested: 8 / 15 / 41 / 4 | config.json; data contract section 6; overall.json segments_* | OK |
| 86-95 | High-risk table (8 rows) | segments.csv rows 2-9; adjusted.csv rows 2-9; dedup_comparison.csv | OK (every cell checked) |
| 97 | "logistic regression, HC1 errors" | no run file records the model specification (adjusted.csv has only n_controls=14, converged, AME) | not in the files (C2) |
| 99 | Duplicates "from 48.0% to 92.9% for ranks 2 to 6" | segments.csv duplicate_share rows 3-7 | OK |
| 99 | Non Refund: 62.9% Groups, 93.6% TA/TO, median 183, 88.5% Transient | deposit_composition.csv row 3 | OK |
| 99 | Duplicates as several rooms of one booking: "not checked" | none (stated as an unchecked possibility) | OK |
| 99 | 1 previous cancellation 94.4%; 76.2% without dups | segments.csv row 6; hypotheses_dedup.csv row 6 | OK |
| 105-121 | Low-risk table (15 rows) | segments.csv rows 10-24; adjusted.csv rows 10-24; dedup_comparison.csv | OK (every cell checked) |
| 114, 119 | Distribution channel Direct AME -6.1 [-8.0, -4.2] holds; Corporate +1.2 [-0.8, +3.2] does not hold | adjusted.csv rows 13, 17 | OK as numbers; the Corporate result is never discussed (C8) |
| 125 | Too small: Refundable 162, Aviation 235, GDS 193, Other 1 | segments.csv rows 66-69 | OK |
| 129 | Theory rule; H3a/H3b not independent | rule as stated; overall.json theory_verdict | OK |
| 131-140 | Hypothesis table | hypotheses.csv rows 2-9 | OK (copied) |
| 142 | Theory verdict: not falsified | overall.json theory_verdict | OK |
| 144 | H1 and H3b hold both ways; H2 22.4% and 20.4% vs 27.5% | hypotheses_dedup.csv rows 2-5, 8-9; overall_dedup.json | OK |
| 148-152 | Deposit table | deposit_composition.csv | OK (copied, rounded) |
| 154 | 99.4% vs 28.4%; 62.9%, 93.6%, 183, 92.9%, 88.5%; Group 10.1%; Online TA 53.9%; median 57 | deposit_composition.csv; segments.csv row 23 | OK |
| 154 | "Long lead times and the Groups segment have high rates on their own" | segments.csv rows 3, 5, 7; dedup_comparison.csv row 4 (Groups 27.1%, not flagged without dups) | relies on a flag that depends on duplicates, not labelled (C4) |
| 154 | "a non-refundable rate that is cancelled this often is unusual" | no file | not in the files, but hedged ("I am not sure"); OK as stated |
| 154 | 1,037 Non Refund rows without dups, 94.7% | dedup_comparison.csv row 32 | OK |
| 158 | 31,980 (26.8%) duplicates | overall.json duplicate_rows / duplicate_share | OK |
| 158 | Duplicates judged on all 32 columns, incl. excluded ones; source `src/cancel_agent/clean.py` | clean_log_dedup.json ("read 32 non-personal columns", then "dropped exact duplicate rows"); cited code is not a run file | the robustness check relies on excluded columns (C3) |
| 160-169 | Side-by-side table | overall.json, overall_dedup.json | OK |
| 171-184 | 10 of 68 verdicts change; table | dedup_comparison.csv rows 2-11 | OK (every cell checked) |
| 186 | Hold either way / depend on dups / appear only without dups | dedup_comparison.csv | OK (13 low-risk and 4 high-risk flags checked) |
| 186 | Summary and actions label the exceptions | lines 14, 205 | OK |
| 190 | Not causal; who-books checked only for Non Refund; adjusted check did not converge; no-show coding unknown | deposit_composition.csv; adjusted.csv; assumptions.md point 1 | OK |
| 194-199 | Limits | n/a | OK |
| 203 | Action 1: lead time 181+ days, random half, control, measures | segments.csv rows 3, 7 | OK |
| 203 | "earlier ones are easier to resell" | no file | unsupported claim (C5) |
| 204 | Action 2: 94.4%, 76.2% without dups | segments.csv row 6; hypotheses_dedup.csv row 6 | OK |
| 205 | Action 3: agent release deadlines for "rooms they hold but have not sold" | deposit_composition.csv shows only TA/TO and Groups shares; no file shows held blocks | unsupported premise (C6) |
| 207-221 | Critic review table C1-C7 | no `critic_review.md` from an earlier round in RUN | not in the files (C1) |
| 218 | C4 rejected, citing `src/cancel_agent/model.py` | not a run file | not in the files (C2) |
| 225 | validation passed, one currency warning | validation.json | OK |
| 226 | SHA-256 unchanged, `7c2ae42a7353...` | source_check.json | OK |
| 227 | report_check passed | report_check.json (an earlier run of it; at this stage it fails only on the missing critic_review.md) | OK |

## Part 2: recomputation
`critic_recompute.py` reads only the 19 mapped columns, codes `is_canceled ∈ [1]` as cancelled, and applies the filters by reason in the report's order. Every number matches exactly.

| Quantity | Report | Recomputed | Difference | Line |
|---|---|---|---|---|
| Rows loaded | 119,390 | 119,390 | 0 | 61 |
| Party missing removed | 4 | 4 | 0 | 63 |
| Party zero removed | 180 | 180 | 0 | 64 |
| adr missing/negative removed | 1 | 1 | 0 | 65 |
| adr > 5000 removed | 1 | 1 | 0 | 66 |
| Lead time invalid removed | 0 | 0 | 0 | 67 |
| Rows analysed | 119,204 | 119,204 | 0 | 13, 21, 80 |
| Cancellations | 44,194 | 44,194 | 0 | 13, 80 |
| Overall rate (CI) | 37.1% (36.8-37.3) | 37.07% (36.80-37.35) | 0.0 pp | 13, 80 |
| Revenue at risk | 16,721,230 | 16,721,229.62 | 0 | 13, 80 |
| Segments high / low / not flagged / too small | 8 / 15 / 41 / 4 | 8 / 15 / 41 / 4 | 0 | 82 |
| special_requests_bin = 0 | 70,199; 47.8% | 70,199; 47.77% | 0 | 88 |
| lead_time_bin = 181-365 | 21,533; 55.5% | 21,533; 55.46% | 0 | 89 |
| deposit_type = Non Refund | 14,586; 99.4% | 14,586; 99.36% | 0 | 90 |
| market_segment = Groups | 19,790; 61.1% | 19,790; 61.11% | 0 | 91 |
| previous_cancellations_bin = 1 | 6,048; 94.4% | 6,048; 94.44% | 0 | 92 |
| lead_time_bin = >365 | 3,147; 67.7% | 3,147; 67.65% | 0 | 93 |
| meal = FB | 798; 59.9% | 798; 59.90% | 0 | 94 |
| previous_cancellations_bin = 2+ | 431; 52.9% | 431; 52.90% | 0 | 95 |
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
| Duplicates (information only) | 31,980 on all 32 columns | 37,181 on the 19 analysed columns | definitions differ | 158 (C3) |

The Wilson CIs and revenue at risk for all 23 flagged segments also match the report to the rounding shown.

## Part 3: consistency
- Segment sizes add up to 119,204 for all 15 characteristics (recomputed). OK.
- Every rate lies inside its own CI (segments.csv, hypotheses.csv, hypotheses_dedup.csv). OK.
- Numbers are identical wherever they appear (summary, tables, text, robustness, actions): 37.1%, 27.5%, 31,980, 87,224, 16,721,230, 47.8/33.3, 55.5/39.7, 99.4/94.7, 94.4/76.2, 1,037, 62.9/93.6/88.5/92.9, 183. OK.
- High-risk and low-risk labels follow the stated rule: my verdicts agree with all 68 segment verdicts in the main run. OK.
- The "Read this first" count and the critic table do not match any review file in RUN (C1).

## Part 4: sense
- The report answers the business question: it lists the characteristics with the highest rates and gives tested actions. OK.
- The conclusions follow from the verdicts. The theory verdicts (main run: not falsified; without duplicates: inconclusive) follow the stated rule. OK.
- The limits are stated: associational, multiple comparisons, duplicates, cancel-and-rebook, unknown no-show coding. OK.
- Every action is tied to a flagged segment, with a random half, a control and measures. Action 3 rests on an agent-block premise that no file shows (C6). Action 1 contains an unsupported aside (C5).
- The only two adjusted checks that converged include one (Corporate channel) where the low-risk flag does not hold. The text never mentions this, and line 186 lists this flag as holding either way (C8).

## Part 5: checklist
1. Outcome coding: OK. `positive_values = [1]`; outcome values are {0, 1}; 37.1% is plausible. No-show coding cannot be verified from the mapped columns, and line 190 and assumptions.md point 1 say so.
2. Leakage: OK. No segment with n ≥ 400 is at exactly 0% or 100%. Non Refund is at 99.4%, and the report already questions what that label means. Nights are booked weekend plus week nights, not a total-stay column.
3. Personal data: OK. `dropped_pii` is empty, and no `agent` or `company` values are printed.
4. Filters: OK. Every dropped row is counted with a reason, and I recomputed each count.
5. Excluded columns: C3. The duplicate definition, and so the whole "without duplicates" robustness check, uses the excluded leakage and post-booking columns.
6. Causal wording: OK. No "drives", "raises" or "lowers"; adjusted checks are called associational.
7. Deposit gap: OK. It is explained by who books (deposit_composition.csv), not presented as a cause. One supporting sentence leans on the Groups flag, which depends on duplicates (C4).
8. Conclusions that depend on duplicates: mostly labelled (lines 14, 15, 186, 205); one is not labelled (C4).
9. H3a and H3b: OK. They are stated as one idea, not independent evidence, and are not used in the theory verdict.
10. Money labels: C7 (line 66). The rest is labelled "in the file's currency (assumed EUR)".
11. Other columns: OK. All 6 unmapped columns are listed; 19 mapped + 7 excluded + 6 = 32.

## Issues
| ID | Severity | Where (report line) | Issue | Evidence | Suggested fix |
|---|---|---|---|---|---|
| C1 | medium | lines 9, 207-221 | "Read this first" and the critic table report 7 points (C1-C7) and say the critic's audit is in `critic_review.md` "unedited". No such review existed in RUN before this one, so these responses cannot be checked against any file, and they do not match this review. | No `critic_review.md` in RUN at audit time; `report_check.py` failed with "critic_review.md not found in the run folder". | Rebuild "Read this first" and the critic table from this review (C1-C8). |
| C2 | low | line 97; line 218 | The model specification "logistic regression, HC1 errors" is not recorded in any run file. The response to an earlier critic cites pipeline source code instead of a run file. | adjusted.csv has AME, CI, converged and n_controls only. | Write the model specification into a run file (for example a column or note with adjusted.csv), or drop the detail. |
| C3 | medium | line 158 (affects 13, 160-186) | The duplicate definition uses all 32 columns, including the excluded leakage and post-booking columns (`reservation_status`, `reservation_status_date`, `assigned_room_type`, `booking_changes`, ...). So every "with/without duplicates" verdict relies on excluded columns, some of them outcome-related. Rows of one booking that differ only in an excluded column are not treated as copies. | On the 19 analysed columns, 37,181 of the 119,204 rows are exact copies, against the 31,980 reported (critic_recompute.json `duplicates_on_mapped_columns_only`). | State plainly that the duplicate count depends on excluded columns and is a lower bound. Report the count on the analysed columns as a sensitivity check, or define duplicates on the analysed columns only. |
| C4 | medium | line 154 | "Long lead times and the Groups segment have high rates on their own" supports the deposit-trap explanation with the Groups flag. That flag depends on keeping duplicates, and the sentence does not say so. | dedup_comparison.csv row 4: Groups 61.1% → 27.1%, high-risk → not flagged. | Add "(Groups only with duplicates kept)", or base the explanation on the lead-time flags that hold both ways. |
| C5 | low | line 203 | "earlier ones are easier to resell" is a general claim that no run file shows. | No file has cancellation timing or resale data. | Mark it as an assumption or remove it. The measure itself can stay. |
| C6 | low | line 205 | Action 3 assumes Non Refund and Groups bookings are agent-held rooms "they hold but have not sold" (blocks). No file shows held blocks or allotments. | deposit_composition.csv shows only the TA/TO (93.6%) and Groups (62.9%) shares. | Say this is an unchecked premise to confirm with the booking system before running the test. |
| C7 | low | line 66 | "adr above 5000 per night" gives an amount of money without a currency label. | mapping.json `currency: null`; assumptions.md point 7. | Write "above 5000 per night in the file's currency (assumed EUR)". |
| C8 | low | lines 114, 119, 186 | Only two adjusted checks converged. In one of them, the Corporate channel's low-risk flag does not hold (+1.2 pp, CI includes 0). The text never mentions this, and line 186 lists "Corporate segment and channel" among the flags that hold "either way" (true only for duplicates). | adjusted.csv row 17: converged=True, holds_when_adjusted "no (CI includes 0)". | Add one sentence: the Corporate channel flag does not hold once other characteristics are held equal. |
