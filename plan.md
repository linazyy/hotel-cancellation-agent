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
Cancellation **rises with uncertainty** about the stay: the more time there is, and the more that can change before arrival, the likelier plans change. It **falls with commitment**: guests who put effort into a booking, or who have a record of keeping bookings, follow through.

| | Hypothesis | Bins in its range | Expected flag (decision rule below) |
|---|---|---|---|
| H1 | Uncertainty: long lead times raise cancellation | lead time 181–365 and >365 days | **high-risk** |
| H2 | Commitment: effort invested lowers cancellation | special requests 1 and 2+ | **low-risk** |
| H3 | Commitment through past behaviour: a cancelling history raises cancellation | previous cancellations 1 and 2+ | **high-risk** |

**Verdict for each hypothesis**, applied to the bins in its range:
- **supported**: every bin gets the expected flag;
- **contradicted**: any bin gets the opposite flag;
- **too small to judge**: no bin is contradicted, and every bin without the expected flag is too small to judge (n < 400);
- **not supported**: otherwise, i.e. at least one bin is large enough to judge but is not flagged as expected, and none is contradicted;
- **not testable**: the column is missing from the data.

**What would prove the theory wrong:** the theory is **not supported if H1 and H2 both fail**, where *fail* means *not supported* or *contradicted*. *Too small to judge* and *not testable* do not count as failure. If one of H1 and H2 fails and the other cannot be judged, the theory verdict is **inconclusive**.

```mermaid
graph LR
  LT[Lead time] -->|+ uncertainty| C[Cancellation]
  SR[Special requests] -->|- commitment| C
  PC[Previous cancellations] -->|+ past behaviour| C
  SEG[Market segment / channel / deposit type] -.->|confounds| C
  SEG -.-> LT
```

## Method
The defaults live in [src/cancel_agent/contract.py](src/cancel_agent/contract.py) and can be changed.

1. **Segments.** A segment is one level of one characteristic. The characteristics used, when the data has them:
   - lead time (0–7, 8–30, 31–90, 91–180, 181–365, >365 days);
   - market segment, distribution channel, customer type, deposit type;
   - repeat guest, previous cancellations (0 / 1 / 2+), special requests (0 / 1 / 2+), parking (0 / 1+);
   - hotel, arrival month, party size, nights, adr bins.
2. **Measured for every segment:**
   - n, cancellations, cancellation rate, and a 95% Wilson confidence interval (CI);
   - **revenue at risk**: the sum of adr × (weekend + week nights) over cancelled bookings, in EUR. This is gross booked revenue, before any rooms were rebooked;
   - the share of rows that are exact duplicates.
3. **Decision rule** (configurable):
   - **High-risk (flagged):** rate ≥ overall + 10 pp **and** the CI lower bound is above the overall rate.
   - **Low-risk:** rate ≤ overall − 10 pp **and** the CI upper bound is below the overall rate.
   - **Too small to judge:** n < 400. These segments are neither flagged nor cleared.
4. **Ranking.** Flagged segments are ranked by revenue at risk.
5. **Supporting adjusted check.** For **each** high-risk or low-risk segment, one logistic regression of cancellation on an indicator for that segment plus all the other characteristics. The segment's own characteristic is left out. Each uses statsmodels with HC1 robust errors, and the result is reported as the average marginal effect of the indicator, in percentage points. It is used only to say whether a flagged link still holds when the other characteristics are held equal. It is associational, not causal.
6. **Deposit trap.** This is documented, not tested as a hypothesis. In the raw data, Non Refund bookings cancel 99.4% of the time against 28.4% for No Deposit. But Non Refund bookings are a different kind of booking: 63% are group bookings, and their median lead time is 183 days against 56 for No Deposit. Country is not used as evidence here because it is excluded as possible leakage (item 8). The report shows this composition and states what a fair test would be: a randomised trial of deposit policy.
7. **Duplicates.** 31,994 rows (26.8%) are exact duplicates. The data has no booking ID, so they may be real separate rooms in group bookings. The **main run keeps them**. If they are not independent bookings, n is overstated and the CIs are too narrow. A **deduplicated robustness run** reports which flags change.
8. **Exclusions, each one printed with its row count and reason:**
   - Leakage, never used:
     - `reservation_status` matches the outcome exactly;
     - `reservation_status_date` is recorded after the outcome;
     - `assigned_room_type` is set at check-in;
     - **`country`** is excluded as a precaution. In this file PRT makes up 62% of cancelled bookings but only 28% of kept ones, and PRT bookings cancel at 56.6% against 23.6% for all others. A gap that large is what we would see if country were recorded differently for guests who never arrived. This file cannot show whether that is the case, so country is left out rather than risk leakage.
   - Possibly recorded after booking, so kept out of the model: `booking_changes`, `days_in_waiting_list`.
   - Rows dropped: 0 guests (180), adr < 0 (1), adr > 5000 (1), missing `children` (4). That is about 186 in total; the exact count comes from the cleaning step, since the filters may overlap.
9. **Limits stated in every report:**
   - associational, not causal;
   - multiple comparisons: dozens of segments are tested, so a few may pass the rule by chance, and flags are leads to test, not proof;
   - duplicates;
   - revenue at risk ignores rebooking.

## The agent
- **Analyst:** [.claude/skills/analyze-cancellations/SKILL.md](.claude/skills/analyze-cancellations/SKILL.md). Each run follows the same pipeline:
  1. privacy screen;
  2. column mapping;
  3. Python tools (validate → clean → segments → model → dedup run);
  4. draft report;
  5. **critic sub-agent** ([.claude/agents/critic.md](.claude/agents/critic.md)), with a clean context and read-only tools;
  6. at most one round of fixes;
  7. final report with a **Critic review** section, then `report_check`.
- **Numbers come only from deterministic Python** in [src/cancel_agent/](src/cancel_agent/). The language model never computes a number.
- **Model:** Claude Opus 5.5 (`claude-opus-5-5`) via Claude Code 2.1.337. Headless runs record the model in the init event of `logs/runs/*.jsonl`.
- **Seeds:** the pipeline is deterministic. `tests/make_variants.py` uses seed 20595.

## Development and evaluation
- **Versions:**
  - `agent-v0` is a bare prompt, as a baseline;
  - `agent-v1` adds the skill, the critic and the tools;
  - `agent-v2` and later each fix a mistake in [mistakes.md](mistakes.md). Every change goes into [CHANGELOG.md](CHANGELOG.md) with a git tag.
- **Test suite**, scored per version in `results/version_scores.csv`:
  - hotel golden numbers, checked against `tests/reference.py` and a hand recomputation in Excel;
  - reuse traps V1 to V4:
    - V1: renamed columns and Canceled/Not_Canceled coding;
    - V2: no deposit column;
    - V3: a leakage column under an innocent name;
    - V4: fake guest names and emails.
- **Cut rule:** if run A is not done by Sun 6 Dec 12:00, drop V3–V4 and the v0 runs on the variants.

## Analysis choices (numbered, for traceability)
1. Keep duplicate rows in the main run; dedup as robustness.
2. Exclude `country` as possible leakage.
3. Drop the rows listed in method item 8: about 186; the exact count comes from the cleaning step.
4. Flag threshold: +10 pp, with CI lower bound above overall. Minimum n = 400.
5. Lead-time bin edges: 7 / 30 / 90 / 180 / 365 days.
6. Wilson 95% CIs; HC1 errors in the logit.
7. Revenue at risk = adr × total nights for cancelled bookings, before any rebooking.
8. Categorical levels with fewer than 100 bookings are pooled into "Other"; missing categories become "Unknown".
