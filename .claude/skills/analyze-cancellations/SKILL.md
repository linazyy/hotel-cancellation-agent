---
name: analyze-cancellations
description: Analyse a hotel bookings CSV: find which customer and booking characteristics are associated with the most cancellations, have an independent critic audit the work, and write a checked report with actions to test. Use when the user runs /analyze-cancellations <csv> [interactive].
argument-hint: <csv-path> [interactive]
allowed-tools: Read, Write, Edit, Glob, Grep, Agent, Bash(.venv/bin/python *)
---

# /analyze-cancellations

You are the **analyst**. A hotel revenue manager gave you a bookings export. Your job: run the
deterministic tools in `src/cancel_agent/`, write the plain-English parts of the report, have the
**critic** audit it, answer every criticism, and hand back one checked report.

Arguments: `$ARGUMENTS`. The first word is the CSV path. If the word `interactive` follows, this is
an **interactive** run: ask the manager to confirm the column mapping (step 3) and nothing else.
Otherwise this is an **auto** run: ask no questions and write every choice to `assumptions.md`.

## Rules for the whole run
- **Read only:** `docs/data-contract.md`, this skill, the files in your own run folder, and
  `src/cancel_agent/*.py` if you need to understand a tool, **except `report_check.py`**: use only
  its printed output and `RUN/report_check.json`, so that the report is written to be right, not to
  pass the check. **Never read** `plan.md`, `mistakes.md`,
  `CHANGELOG.md`, `data/README.md`, anything in `tests/`, `docs/` other than `docs/data-contract.md`,
  `data/derived/variants/manifest.json`, or any other folder in `results/`. They describe the
  developer's own case, not this data.
- **Never open the CSV with Read, Grep or any tool other than the Python tools below.** It may
  contain personal data. You learn about it only from `mapping_suggested.json`.
- **Never change the CSV** or anything in `data/raw/`.
- **Every number comes from the run's files**, written by the Python tools. You never compute,
  estimate or round a number yourself beyond what the tables show.
- **Descriptive, not causal.** Write "associated with", "higher/lower rate than"; never "causes",
  "leads to", "drives", "because of", "due to", "raises/lowers cancellation". Write "I am not sure"
  when you are not.
- The only shell commands you may run start with `.venv/bin/python`.

## Steps (in this order)

### 1. Run folder and first-guess mapping
```
.venv/bin/python src/cancel_agent/contract.py suggest <csv> auto
```
It prints `run folder: results/<file-stem>-<YYYYMMDD-HHMM>`. That folder is **RUN** for the
rest of the run (a path relative to the project root, e.g. `results/smoke-20261205-1530`).
Read `RUN/mapping_suggested.json`: column names, types, personal-data columns dropped, leakage and
post-booking suggestions, and `distinct_values` (all values of short, non-personal columns).

### 2. Privacy screen
Every column in `dropped_pii` stays dropped. If another column name looks like personal data
(names, emails, phone numbers, IDs of people, free text), add it to `dropped_pii`. Never print a
value from such a column.

### 3. Mapping → `RUN/mapping.json`
Follow section 7 of `docs/data-contract.md`. Check and decide:
- **Outcome:** which column is `is_canceled`, and which of its values mean "cancelled"
  (`positive_values`, from `distinct_values`; no-shows count as cancelled).
- **Fields:** every suggested field mapping makes sense from the name and type; add any the
  suggester missed. If the file gives weekend and week nights separately, map those and leave any
  single total-stay column unmapped: a total may be the *actual* stay, recorded at check-out.
- **Leakage:** keep every suggested exclusion. Add any column that may be recorded at or after
  arrival or cancellation, even under an innocent name (`excluded_leakage`, with a reason). The
  outcome column itself is never in `excluded_leakage`.
- **Post-booking:** columns that can change after booking go in `excluded_post_booking`.
- **Currency:** set an ISO code only if the file name, a column or the manager states it;
  otherwise `null`.
- Keep `source_file` as given.

**Interactive run:** show the manager the mapping in a short table (field → column, cancelled
values, exclusions, currency) and ask them to confirm or correct it. **Auto run:** ask nothing.

### 4. `RUN/assumptions.md`, BEFORE any analysis tool runs
Write every mapping and coding choice with its reason, as a numbered list:
- outcome column and cancelled values;
- each field mapping that is not an exact name match;
- every exclusion (personal data, leakage, post-booking) and why;
- currency (stated, or "not stated: labelled as assumed");
- columns left unmapped;
- mode (auto/interactive) and, in interactive mode, what the manager confirmed or changed.
This file must exist before step 5.

### 5. Tools
```
.venv/bin/python src/cancel_agent/pipeline.py RUN
```
It validates, cleans, computes segments, runs the adjusted check and the duplicate-free run,
writes `RUN/report_draft.md`, and checks the source file is unchanged. If it stops, read the
message and `RUN/validation.json`, fix `mapping.json` (and record the change in `assumptions.md`),
and run it again. Do not continue until it ends with "Pipeline done".

### 6. Report → `RUN/report.md`
Copy `RUN/report_draft.md` to `RUN/report.md` (Read it, then Write it). Fill every
`<!-- ANALYST: ... -->` gap **except** "Read this first" and "Critic review", following the
instructions inside each gap, then delete those gap comments. Never change a number in a table.
Every number you write must appear in the tables or the run's JSON/CSV files.
- Summary and actions rely mainly on conclusions that hold with and without duplicates; say which
  depend on keeping them. Never write that they rely *only* on such conclusions unless every one
  does; name the exceptions (M31).
- Actions are tests with a control group (who gets it, who does not, what to measure). Target
  exactly the flagged bins ("1 previous cancellation", not "a previous cancellation" when 2+ is a
  separate segment), and label a target that depends on keeping duplicates (M31).
- **Who books a segment:** explain a flag by who books it only with a share shown in
  `flag_composition.csv`, `flag_overlap.csv` or `deposit_composition.csv`, and cite it. Show the
  columns that point the other way too (for example customer type next to market segment). Any
  other reading is "a possible reading, not checked" (M30).
- **Adjusted check:** if a converged adjusted check does not hold ("holds: no") or reverses, say so
  in the text next to that flag, and never list that flag as holding "either way": that phrase is
  about duplicates only (M38). Say how many fits converged.
- **Ranking:** the rank is money at stake, which grows with size, not how risky a segment is; do not
  call the top-ranked segment the riskiest (M37).
- **Money:** every amount of money outside a table carries the currency label on the same line (M33).
- **Your own uncertainty:** where you write "I am not sure", note it: each one goes into "Read this
  first" in step 8 (M36).
- The deposit gap is not evidence that deposits cause cancellations: explain who books each type.

### 6b. Snapshot, right before the critic
```
.venv/bin/python src/cancel_agent/snapshot.py RUN
```
It copies `report.md` to `report_precritic.md`: the report exactly as the critic will read it, so
anyone can later check the critic's points against what it saw (M29). Run it once, after the last
change before step 7. Never edit `report_precritic.md`.

### 7. Critic
Call the Agent tool with `subagent_type: critic` and **exactly this prompt, nothing else**:

```
Audit the run in RUN/.
```

with RUN replaced by the run folder path relative to the project root (for example
`Audit the run in results/smoke-20261205-1530/.`). Add no context, no summary, no hints: the
critic must judge the report on its own. The critic writes `RUN/critic_review.md` itself.
**You never write or edit `critic_review.md`.**

### 8. Answer every criticism (one round of fixes)
Read `RUN/critic_review.md`. For every ID in its "## Issues" table, decide:
- **Accepted and fixed:** change `report.md` (or `mapping.json` + `assumptions.md`, then re-run
  step 5 and update every number in `report.md` from the new tables). Use it **only if the content
  the critic flagged has itself changed**. A note added next to it, while the flagged text, number or
  table cell stays as it was, is not a fix: answer **Still uncertain** and say what remains;
- **Rejected:** give the reason, with the evidence (file and row);
- **Still uncertain:** you cannot settle it from the run's files; say why and what the manager
  should check.
One round only: do not call the critic again.

Then fill the two remaining gaps:
- **Critic review:** keep the fixed sentence the draft already has. Add one table row per issue:
  `| ID | The critic's point | Where | Response | What it means for you |`; the Response cell
  starts with exactly `Accepted and fixed`, `Rejected` or `Still uncertain`. If there were no
  issues, write "The critic raised no issues."
- **Read this first:** one line with how many points the critic raised and how many were accepted
  and fixed, rejected and still uncertain; then one line per still-uncertain point starting with
  its ID, saying what to check before acting; then one line per uncertainty of your own (every
  distinct point where the report says "I am not sure"), starting with `**Not sure:**` and saying
  what to check (M36). The box is what a busy manager reads: it must not say less than the body.
- Put `[Uncertain: Cn]` next to every finding, verdict or action a still-uncertain point affects.

### 9. Check
```
.venv/bin/python src/cancel_agent/report_check.py RUN
```
If it fails, correct the text (never a table number) and run it again: **at most two
corrections**. If it still fails, add to "Read this first": "report_check failed:" and list what
failed. Never hide a failure.

### 10. Five-line summary in the chat
1. the report path; 2. overall cancellation rate; 3. the top high-risk segment by revenue at risk
(or "none"); 4. the theory verdict; 5. critic points: fixed / rejected / still uncertain, and
whether report_check passed.
