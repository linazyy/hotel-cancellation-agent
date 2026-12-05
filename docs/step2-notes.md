# Step 2 notes: the agent's tools and how they were checked

A development record of step 2 in [plan.md](../plan.md), kept as source material for `verification.md` and `error_analysis.md`. Each number names the file it comes from: `results/reference/` (written by `tests/reference.py`) or the `clean_log.json` of a pipeline run.

## 1. Purpose
The agent has two halves:
- **Language-model parts** (step 3): reading the manager's file, mapping its columns, writing plain-English text, and the critic.
- **Deterministic Python** (step 2): every number in the report. The same file always gives the same numbers, and the language model never computes a number.

Step 2 builds that Python and the tests that show its numbers are correct. No agent run has happened yet.

## 2. How one run flows
A run starts from `results/<run>/mapping.json`, written by the analyst in step 3. It records:
- the outcome column and which value means "cancelled";
- which columns map to which standard field;
- the currency (optional);
- which columns are excluded, and why.

[pipeline.py](../src/cancel_agent/pipeline.py) then runs seven steps and stops at the first failure:

```
validate → clean → segments → adjusted check → (clean + segments without duplicates) → report draft → input file unchanged?
```

## 3. The tools (`src/cancel_agent/`)

### contract.py: the rules in code
- **Standard fields:** 20 fields (outcome, hotel, lead time, deposit type, market segment, …), each with the names other booking systems often use (e.g. `booking_status` → outcome, `avg_price_per_room` → adr).
- **Never-use lists:**
  - **leakage:** `reservation_status`, `reservation_status_date`, `assigned_room_type`, `country`, car parking, and name patterns such as *status*, *check-in*, *no-show*, *parking*;
  - **post-booking:** `booking_changes`, `days_in_waiting_list`;
  - **personal data:** email, phone, card, passport, guest names, guest IDs, ….
- **The outcome's exemption from the leakage patterns comes from its role, not its name.** `booking_status` matches the pattern *status*. It is exempt only when it is the column mapped as the outcome; mapped as a characteristic, it is rejected.
- **Defaults:** +10 pp threshold, minimum n = 400, 95% CIs, adr cut-off 5,000, rare levels (< 100) pooled, bin edges, seed 20595.
- **Money label:** the mapping's `currency`, or "in the file's currency (assumed EUR)".
- **Suggest mode:** a first-guess mapping from column names only. It never reads a personal-data column and never guesses the currency.
- **It is the only tool that knows column names** (enforced by a test).

### validate.py: stop before anything goes wrong
- **Stops** if:
  - there is no outcome, or a mapped column is missing from the file;
  - a personal-data, leakage or post-booking column is used as a characteristic;
  - a personal-data column is not declared;
  - no row has the "cancelled" value;
  - the outcome column is also declared as leakage (a contradictory mapping).
- **Warns** if the outcome does not have exactly two values, a known leakage column is not declared, or no currency is given.
- Counts rule breaks and records the input file's SHA-256.

### clean.py: one clean table
1. Reads only non-personal columns.
2. Marks exact duplicate rows; the robustness run drops them.
3. Renames columns to the standard fields and codes the outcome as 0/1.
4. Applies the row filters, printing the count and reason after each: missing outcome, missing or zero guests, negative or missing adr, adr above 5,000, invalid lead time. On `hotels.csv` this removes **186 rows (119,390 → 119,204)**, as recorded in `clean_log.json` and confirmed by `reference.py`.
5. Builds the bins:

   | Characteristic | Bins |
   |---|---|
   | Lead time | 0–7 / 8–30 / 31–90 / 91–180 / 181–365 / >365 |
   | adr | 0–50 / 51–100 / 101–150 / 151–200 / >200 |
   | Nights | 0–2 / 3–4 / 5–7 / >7 |
   | Party size | 1 / 2 / 3 / 4+ |
   | Previous cancellations, previous kept bookings, special requests | 0 / 1 / 2+ |

6. Changes month numbers to names, pools levels with fewer than 100 bookings into "Other", and labels missing categories "Unknown".

### segments.py: the core analysis
- **A segment** is one level of one characteristic. There are 15 characteristics: hotel, lead time, deposit type, market segment, channel, customer type, repeat guest, previous cancellations, previous kept bookings, special requests, meal (exploratory), arrival month, party size, nights and adr.
- **For each segment:** n, cancellations, rate, 95% Wilson CI, difference from the overall rate in pp, revenue at risk (adr × nights over cancelled bookings), and the share of duplicate rows.
- **Decision rule:**
  - high-risk: rate ≥ overall + 10 pp and the CI lower bound is above the overall rate;
  - low-risk: the mirror image;
  - too small to judge: n < 400;
  - both ±10 pp boundaries count.
- **Hypotheses** (results: supported / contradicted / not supported / too small to judge / not testable):

  | | Statement | Bins | Expected |
  |---|---|---|---|
  | H1 | long lead times are associated with higher cancellation | lead time 181–365, >365 | high-risk |
  | H2 | special requests are associated with lower cancellation | special requests 1, 2+ | low-risk |
  | H3a | a cancelling history is associated with higher cancellation | previous cancellations 1, 2+ | high-risk |
  | H3b | a record of kept bookings is associated with lower cancellation | previous kept bookings 1, 2+ | low-risk |

  H3a and H3b are two signs of one idea, not independent evidence.
- **Theory verdict, from H1 and H2 only.** *Fail* means not supported or contradicted; too small to judge and not testable are not failures.

  | H1 \ H2 | supported | not supported | contradicted | too small to judge | not testable |
  |---|---|---|---|---|---|
  | **supported** | not falsified | inconclusive | inconclusive | not falsified | not falsified |
  | **not supported** | inconclusive | not supported | not supported | inconclusive | inconclusive |
  | **contradicted** | inconclusive | not supported | not supported | inconclusive | inconclusive |
  | **too small to judge** | not falsified | inconclusive | inconclusive | inconclusive | inconclusive |
  | **not testable** | not falsified | inconclusive | inconclusive | inconclusive | inconclusive |

  - **not supported:** both fail;
  - **not falsified:** neither fails and at least one is supported;
  - **inconclusive:** everything else, including every mixed result.
- **Deposit composition:** who books each deposit type (median lead time; top market segment, channel and customer type with their shares).

### model.py: the adjusted check
- For each flagged segment, one logistic regression: cancellation on "in this segment or not" plus all the other characteristics (the segment's own characteristic is left out), with HC1 robust errors.
- It reports the average marginal effect in pp with a CI, and whether the link holds, reverses, or does not hold.
- Failures are reported, not hidden.
- It is associational only: it holds the *recorded* characteristics equal.

### draft_report.py: the report, with every number filled in
The sections, in order:
1. business question;
2. summary;
3. data used (mapping, columns not used with reasons, row filters);
4. **other columns in your data**;
5. overall rate and decision rule;
6. high-risk segments ranked by revenue at risk;
7. figure;
8. low-risk segments;
9. too small to judge;
10. theory and hypotheses;
11. deposit trap;
12. **main run vs no duplicates, side by side**;
13. what this report does not show;
14. limits (including multiple comparisons);
15. actions to test;
16. critic review;
17. checks passed;
18. assumptions.

The plain-English parts are `<!-- ANALYST -->` gaps, filled in step 3.

### report_check.py: the last gate
It fails the report if:
1. a number is not found in the files the pipeline wrote (allowing for rounding and % ↔ fraction);
2. causal wording is used, unless the sentence is negated: "causes", "leads to", "due to", "effect of", "raise(s) / lower(s) cancellation", "rises / falls with", …. "Associated with lower cancellation" and "CI lower bound" pass;
3. a required part is missing: the business question word for word; Critic review with Flagged / Fixed / Still uncertain; Limits mentioning multiple comparisons; "Other columns in your data" naming every unused column;
4. an analyst gap is left.

### common.py
Run folders, reading the mapping, file hash, Wilson interval, the list of unused columns, and the step logger.

## 4. How the tools were checked

| Check | What it shows |
|---|---|
| `tests/reference.py` | An independent recomputation that shares no code with the tools. It writes `results/reference/hotels_reference.csv` (headline rates and the evidence for exclusions, duplicates and outcome coding) and `hotels_columns.csv` (a profile of every column). |
| `tests/test_tools.py`, **104 tests, all passing** | <ul><li>**Arithmetic:** Wilson CI, revenue at risk, bins.</li><li>**Decision-rule edges:** n = 399 vs 400, exactly ±10 pp, the CI clause.</li><li>**Logic:** hypothesis results, and **all 25 theory-verdict cells** against a hand-written table.</li><li>**Contract:** personal-data and leakage detection; mapping suggestions; the outcome exempt from *status* by role; money label.</li><li>**Gates:** `validate` and `report_check`.</li><li>**Golden tests on `hotels.csv`:** 0.370 raw, 0.3707 filtered, 186 rows dropped, rates matching the reference, no parking segment, H3a/H3b present.</li><li>**Generality:** no `hotels.csv`-only column name in any tool except `contract.py`.</li></ul> |
| `tests/make_variants.py` | Builds a 500-row smoke file and the V1–V4 trap files (20,000 rows, seed 20595) with a `manifest.json`. V1's `booking_status` outcome passes `validate` and is not listed as leakage; 7,390 of 20,000 rows are cancelled, matching the sample rate in the manifest. |
| Full pipeline test on `hotels.csv` (scratchpad, not `results/`) | It runs end to end; all 400 numbers in the draft trace to the run's files; the only `report_check` failure is the unfilled analyst gaps; the raw file's hash is unchanged. |
| grep | The 17 `hotels.csv`-only column names have 0 hits in the tools outside `contract.py`. |
| git | `__pycache__/`, `.pytest_cache/` and `data/derived/` are ignored; no cache file is committed. |

## 5. Mistakes found and fixed (details in [mistakes.md](../mistakes.md))

| ID | Type | What went wrong | Found by |
|---|---|---|---|
| M5 | E2 | Wilson CI not exactly 0 / 1 at 0% / 100%, which crashed the figure | pytest |
| M6 | E2 | A segment exactly −10 pp below the overall rate was not marked low-risk (floating point) | pytest |
| M7 | E7 | `CLAUDE.md` would have made manager runs follow the hotels plan; the country reason quoted hotels figures | Lina |
| M8 | E6 | Parking used as a characteristic despite 0 cancellations out of 7,409 bookings, so likely leakage | external review, verified by Lina |
| M9 | E7 | Booking-time columns left out with no reason, including the "record of kept bookings" the theory names | Lina |
| M10 | E4 | A causal DAG and causal verbs in a descriptive plan, also printed in every report | Lina; Claude found the verbs |
| M11 | E6 | The outcome's exemption from the leakage patterns went by name, so `booking_status` mapped as a characteristic passed validation | pytest (test asked for by Lina) |
| M12 | E7 | The theory-verdict code did not match `plan.md`: a mixed result gave "not falsified", and some cells were undefined | Lina |

Smaller fixes:
- the duplicates sentence now says it counts the analysed rows;
- a hard-coded hotels level (`"Groups"`) was removed;
- `revenue_at_risk_eur` was renamed `revenue_at_risk`;
- the first causal-word ban also flagged "associated with lower cancellation" and was corrected before any commit.

## 6. Decisions made in this step (by Lina)
- **Run isolation:** `CLAUDE.md` is split into three parts (always / building and testing / during a run).
- **Golden values:** 0.370 raw, 0.3707 filtered.
- **Duplicates:** kept in the main run, shown side by side with the no-duplicates run.
- **Parking:** excluded and marked post-hoc.
- **H3a / H3b:** H3b was added before its results were seen; the theory test uses H1 + H2 only.
- **meal:** an exploratory segment.
- **Not analysed, with reasons:** `reserved_room_type`, `agent`, `company`, and the arrival year, week and day.
- **"Other columns in your data":** a report section, enforced by `report_check`.
- **Currency:** a `currency` field in `mapping.json`.
- **Wording:** "associated with", not causal; no DAG.
- **Theory verdict:** all 25 cells as in section 3.
- **`.gitignore`:** `data/derived/*`, `__pycache__/`, `.pytest_cache/`.

## 7. Files
- **New:** the 9 tools in `src/cancel_agent/`; 3 test scripts in `tests/`; 2 reference files in `results/reference/`; `data/README.md`; this file.
- **Updated:** `plan.md`, `docs/data-contract.md`, `mistakes.md`, `.gitignore`.
- **Not in git:** `data/derived/` (rebuilt by scripts) and the scratchpad tool test.

## 8. Open points for step 3 and later
- **Step 3 not built:** skill, critic, `settings.json`, headless script, smoke test, the three run-isolation guards, and `assumptions.md` written before the tools run.
- **To add to the critic:** treat any segment with exactly 0% or 100% cancellation at n ≥ 400 as a leakage suspect (from M8); check that no claim relies on an excluded column (from M1).
- **No agent run yet.** The H3b results have not been looked at.
- **Prices on another scale:** the adr bins and the 5,000 cut-off assume prices on roughly a EUR scale.
