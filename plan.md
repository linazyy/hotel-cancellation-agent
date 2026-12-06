# Plan: a cancellation-analysis agent for hotel revenue managers

## The user
A **hotel revenue manager**. Not technical: they export bookings from their property management system as a CSV and never read code. They type one command and read one report. They want to know:
- which bookings are risky;
- how much revenue is at stake;
- what they could try next.

How they use it:

```
/analyze-cancellations data/raw/<their-file>.csv              # auto mode (default)
/analyze-cancellations data/raw/<their-file>.csv interactive  # asks them to confirm the column mapping
```

## Business question
**"Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?"**

## Theory
Theory, tested descriptively, not causally: bookings with **more uncertainty** about the stay (more time, and more that can change, before arrival) are expected to **cancel more often**; bookings that show **more commitment** (effort put into the booking, or a record of keeping bookings) are expected to **cancel less often**.

| | Hypothesis | Bins in its range | Expected flag (decision rule below) |
|---|---|---|---|
| H1 | Uncertainty: long lead times are associated with higher cancellation | lead time 181–365 and >365 days | **high-risk** |
| H2 | Commitment: special requests are associated with lower cancellation | special requests 1 and 2+ | **low-risk** |
| H3a | Past behaviour: a cancelling history is associated with higher cancellation | previous cancellations 1 and 2+ | **high-risk** |
| H3b | Past behaviour: a record of kept bookings is associated with lower cancellation | previous bookings not cancelled 1 and 2+ | **low-risk** |

H3a and H3b are two signs of one idea, not independent evidence: both come from the customer's profile (both are 0 when there is none). Each part gets its own verdict.

**Verdict for each hypothesis**, applied to the bins in its range:
- **supported**: every bin gets the expected flag;
- **contradicted**: any bin gets the opposite flag;
- **too small to judge**: no bin is contradicted, and every bin without the expected flag is too small to judge (n < 400);
- **not supported**: otherwise, i.e. at least one bin is large enough to judge but is not flagged as expected, and none is contradicted;
- **not testable**: the column is missing from the data.

**What would prove the theory wrong:** the theory is **not supported if H1 and H2 both fail**, where *fail* means *not supported* or *contradicted*. *Too small to judge* and *not testable* do not count as failure. The theory verdict, from H1 and H2 only:
- **not supported**: H1 and H2 both fail;
- **not falsified**: neither fails, and at least one is supported (both supported, or one supported and the other cannot be judged);
- **inconclusive**: everything else, i.e. a mixed result (one supported, the other fails), one fails and the other cannot be judged, or neither can be judged.

## Method
The defaults live in [src/cancel_agent/contract.py](src/cancel_agent/contract.py) and can be changed.

1. **Segments.** A segment is one level of one characteristic. The characteristics used, when the data has them:
   - lead time (0–7, 8–30, 31–90, 91–180, 181–365, >365 days);
   - market segment, distribution channel, customer type, deposit type;
   - repeat guest, previous cancellations (0 / 1 / 2+), previous bookings not cancelled (0 / 1 / 2+), special requests (0 / 1 / 2+);
   - hotel, arrival month, party size, nights, adr bins;
   - **meal** (exploratory: no hypothesis; a booking-time choice a manager can see).

   **Columns of `hotels.csv` not analysed, and why** (every other column is a characteristic above, or is excluded in item 8):
   - `reserved_room_type`: anonymised codes (A, B, …), so a manager could not act on a flag;
   - `agent`, `company`: anonymised IDs with hundreds of levels. They would add many small segments (more multiple comparisons) and cannot be acted on without the key;
   - `arrival_date_year`: a time trend, not a characteristic of the booking or the customer;
   - `arrival_date_week_number`, `arrival_date_day_of_month`: arrival month already covers seasonality.

   Every report also lists the unused columns of the manager's own file, in the section "Other columns in your data".
2. **Measured for every segment:**
   - n, cancellations, cancellation rate, and a 95% Wilson confidence interval (CI);
   - **revenue at risk**: the sum of adr × (weekend + week nights) over cancelled bookings. This is gross booked revenue, before any rooms were rebooked. It is in the file's currency: `mapping.json` has a `currency` field, and when it is not given the report says "in the file's currency (assumed EUR)". The dataset paper does not state the currency of `hotels.csv` (see `data/README.md`);
   - the share of rows that are exact duplicates.
3. **Decision rule** (configurable):
   - **High-risk (flagged):** rate ≥ overall + 10 pp **and** the CI lower bound is above the overall rate.
   - **Low-risk:** rate ≤ overall − 10 pp **and** the CI upper bound is below the overall rate.
   - **Too small to judge:** n < 400. These segments are neither flagged nor cleared.
4. **Ranking.** Flagged segments are ranked by revenue at risk. This ranks the money at stake, which grows with a segment's size; it is not a ranking of how risky a segment is, and the report says so next to the table (M37).
5. **Supporting adjusted check.** For **each** high-risk or low-risk segment, one logistic regression of cancellation on an indicator for that segment plus all the other characteristics. The segment's own characteristic is left out. Each uses statsmodels with HC1 robust errors, and the result is reported as the average marginal effect of the indicator, in percentage points. It is used only to say whether a flagged link still holds when the other characteristics are held equal. It is associational, not causal. **Control levels that would stop the fit** are merged into that control's most common level, in the model only: a level with fewer than 100 bookings, or one whose bookings all cancel or all do not. In run A, one such level (a pooled "Other" distribution channel with 1 booking, not cancelled) kept 21 of 23 fits from converging (M35, Lina's decision). Merged levels are listed in `adjusted.csv`, and the report says how many fits converged.
6. **Deposit trap.** This is documented, not tested as a hypothesis. In the raw data, Non Refund bookings cancel 99.4% of the time against 28.4% for No Deposit. But Non Refund bookings are a different kind of booking: 63% are group bookings, and their median lead time is 183 days against 56 for No Deposit. Country is not used as evidence here because it is excluded as possible leakage (item 8). The report shows this composition and states what a fair test would be: a randomised trial of deposit policy.
7. **Duplicates.** 31,994 rows (26.8%) are exact duplicates. The data has no booking ID, so they may be real separate rooms in group bookings. **A duplicate is a row equal to an earlier row on every non-personal column**, including the excluded leakage and post-booking columns, which take part in this check only. Without a booking ID, matching on the whole row avoids merging distinct bookings that only look alike on the analysed columns (M32, Lina's decision after run A). As a sensitivity check, the count on the analysed columns alone is also reported: 37,181 of the 119,204 rows analysed in run A, against 31,980 on the whole row (`results/hotels-20261206-0938-critic2-precritic/critic_recompute.json`). The **main run keeps them**. If they are not independent bookings, n is overstated and the CIs are too narrow. A **deduplicated robustness run** is reported **side by side** with the main run: overall rate, segment counts, H1, H2, H3a, H3b, the theory verdict, and a "verdict without duplicates" column next to every flagged segment. The report says which conclusions depend on keeping the duplicates and which hold either way.
8. **Exclusions, each one printed with its row count and reason:**
   - Leakage, never used:
     - `reservation_status` matches the outcome exactly;
     - `reservation_status_date` is recorded after the outcome;
     - `assigned_room_type` is set at check-in;
     - **`country`** is excluded as a precaution. In this file (after the row filters) PRT makes up 62.2% of cancelled bookings but only 28.0% of kept ones, and PRT bookings cancel at 56.7% against 23.6% for all others (`tests/reference.py` → `results/reference/hotels_reference.csv`, rows `country_*`). A gap that large is what we would see if country were recorded differently for guests who never arrived. This file cannot show whether that is the case, so country is left out rather than risk leakage.
     - **`required_car_parking_spaces`** is excluded as a precaution. **This is a post-hoc exclusion**, added after the step-2 tool test, not part of the original plan. Of the 7,409 bookings with 1+ parking spaces (after the row filters), **0** were cancelled, against 39.5% of the rest (`tests/reference.py` → `results/reference/hotels_reference.csv`, rows `parking_excluded`). In the raw file, before filters, it is also 0 of 7,416 (row `parking_excluded_raw`). A rate of exactly 0 in 7,409 bookings is implausible for a booking-time choice and is what we would see if parking were recorded or confirmed at arrival. Found by external review, verified by Lina (mistakes.md M8).
   - Possibly recorded after booking, so kept out of the model: `booking_changes`, `days_in_waiting_list`.
   - Rows dropped: missing `children` (4), 0 guests (180), adr < 0 (1), adr > 5000 (1): **186 in total** (119,390 → 119,204), as printed by `clean.py` and confirmed by `tests/reference.py`.
9. **Limits stated in every report:**
   - associational, not causal;
   - multiple comparisons: dozens of segments are tested, so a few may pass the rule by chance, and flags are leads to test, not proof;
   - duplicates;
   - revenue at risk ignores rebooking.

## The agent
- **Analyst:** [.claude/skills/analyze-cancellations/SKILL.md](.claude/skills/analyze-cancellations/SKILL.md). Each run follows the same pipeline:
  1. privacy screen;
  2. column mapping, then **`results/<run>/assumptions.md` is written before any tool runs** (every mapping and coding choice, with its reason);
  3. Python tools (validate → clean → segments → model → dedup run);
  4. draft report;
  5. **critic sub-agent** ([.claude/agents/critic.md](.claude/agents/critic.md)), with a clean context, a fixed brief (the run folder and nothing else), and read-only tools except for its own files in the run folder. It:
     - audits `report.md` line by line;
     - recomputes the key numbers with its own short code on the source file (non-personal columns only): rows after cleaning, the overall cancellation rate, and the rate of each flagged segment. The code is saved in the run folder; differences are flagged with the line, and the critic never edits a number;
     - checks consistency (segment sizes add up to the total, rates inside their CIs, each number identical wherever it appears) and sense (the report answers the question, conclusions follow from the verdicts, limits are stated, actions are testable);
     - writes `critic_review.md` itself; the analyst never edits it;
  6. at most one round of fixes; each criticism is answered as **accepted and fixed**, **rejected** (with the reason) or **still uncertain**;
  7. final report with a **Critic review** section, a **Read this first** box at the top (the critic's counts and every still-uncertain point), and an **[Uncertain: Cn]** label next to each finding a still-uncertain point affects; then `report_check`.
- **Run isolation** (M7). This plan describes the development case, not a manager's data, so a run never reads it. Three guards:
  1. `SKILL.md` and `critic.md` both say: do not read `plan.md`, `mistakes.md`, `CHANGELOG.md`, `data/README.md` or other runs' results;
  2. the step-3 smoke test checks the run log (`logs/runs/*.jsonl`) for any read of those files;
  3. `tests/score_run.py` fails a run on another dataset if its report contains a fact known only from `hotels.csv`.
- **Numbers come only from deterministic Python** in [src/cancel_agent/](src/cancel_agent/). The language model never computes a number.
- **Model:** Claude Opus 5.5 (`claude-opus-5-5`) via Claude Code 2.1.337. Headless runs record the model in the init event of `logs/runs/*.jsonl`.
- **Seeds:** the pipeline is deterministic. `tests/make_variants.py` uses seed 20595.

## Development and evaluation
- **Versions:**
  - `agent-v0` is a bare prompt, as a baseline;
  - `agent-v1` adds the skill, the critic and the tools;
  - `agent-v2` and later each fix a mistake in [mistakes.md](mistakes.md). Every change goes into [CHANGELOG.md](CHANGELOG.md) with a git tag.
- **Test suite**, scored per version in `results/version_scores.csv`:
  - hotel golden numbers, checked against `tests/reference.py` and a hand recomputation in Excel. Two golden rates: **0.370** on the raw 119,390 rows (before filters), and **0.3707** on the 119,204 rows after filters. The pipeline check uses 0.3707;
  - reuse traps V1 to V4:
    - V1: renamed columns and Canceled/Not_Canceled coding;
    - V2: no deposit column;
    - V3: a leakage column under an innocent name;
    - V4: fake guest names and emails.
- **Critic judged by a person:** run A is also audited by the same critic in a separate fresh session (`claude -p --agent critic`). For run A and V1–V4, Lina decides which criticisms hold, before reading the analyst's response, in `results/critic_judgments.csv`, discussed in `mistakes.md` (section 1.9). Done: every point of the two agent-v3 audits of run A, one point from an extra audit of its final report, and for agent-v4's run A and V1–V4 the medium-severity points only (30 points in all).
- **Cut rule:** if run A is not done by Sun 6 Dec 12:00, drop V3–V4 and the v0 runs on the variants.

## Analysis choices (numbered, for traceability)
1. Keep duplicate rows in the main run; dedup as robustness. A duplicate matches an earlier row on every non-personal column (no booking ID); the count on the analysed columns alone is reported as a sensitivity check (M32).
2. Exclude `country` as possible leakage.
3. Drop the rows listed in method item 8: 186 rows (119,390 → 119,204), from `clean_log.json`.
4. Flag threshold: +10 pp, with CI lower bound above overall. Minimum n = 400.
5. Lead-time bin edges: 7 / 30 / 90 / 180 / 365 days.
6. Wilson 95% CIs; HC1 errors in the logit.
7. Revenue at risk = adr × total nights for cancelled bookings, before any rebooking.
8. Categorical levels with fewer than 100 bookings are pooled into "Other"; missing categories become "Unknown".
9. Exclude `required_car_parking_spaces` as possible leakage (post-hoc, method item 8; M8).
10. Duplicates: main run and dedup run are shown side by side; conclusions that change are labelled as depending on the duplicate choice.
11. Previous bookings not cancelled: bins 0 / 1 / 2+, tested by H3b. The theory's falsification uses H1 and H2 only.
12. `meal` is an exploratory segment. "Undefined" and "SC" stay separate levels (the paper says both mean no meal package), because the tools never recode values that belong to one dataset.
13. `reserved_room_type`, `agent`, `company` and the arrival year, week and day are not analysed, for the reasons in method item 1.
14. Money is labelled with the `currency` in `mapping.json`, or "in the file's currency (assumed EUR)" when it is not given.
15. A characteristic left with one level, because every level was pooled into "Other" (choice 8) or the file has only one, is **not analysable**. It is not a segment, it is not counted among the segments tested, and it is listed with its reason under "Data used" (M17).
16. Adjusted check: control levels with fewer than 100 bookings or a constant outcome are merged into the control's most common level, for the model only (method item 5; M35).
17. Version scores: items the scorer marks "manual" (v0's free-form answers) are judged by Lina in `results/v0_manual_judgments.csv` as pass, partly or fail, and count 1, 0.5 and 0. `tests/apply_judgments.py` writes `results/version_scores_judged.csv`; the automatic score in `results/version_scores.csv` is kept next to it.
