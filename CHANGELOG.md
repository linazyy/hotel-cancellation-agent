# Changelog

Each version of the agent gets an entry and a git tag. Mistakes are described in [mistakes.md](mistakes.md).

## agent-v4 (fixes from run A)
Each change fixes a mistake found in run A (`results/hotels-20261206-0938/`) by Lina, the critics or the separate-session audit (mistakes.md, M29–M38). Scope chosen by Lina: the "must" and "should" fixes. M25–M27 stay open as known limits.

**What the manager reads**
- **M35, adjusted check:** a control level with fewer than 100 bookings, or with an outcome that never varies, is merged into its characteristic's most common level, in the model only, and listed in `adjusted.csv` (`merged_controls`). In run A, one pooled "Other" channel with 1 booking, not cancelled, kept 21 of 23 fits from converging. On `hotels.csv` the tools now converge for 23 of 23, with only that level merged. `status` now says "did not converge" instead of "ok", and the report gives the number of fits that converged. `plan.md` method item 5 and analysis choice 16, with Lina's approval.
- **M36, "Read this first":** it lists the analyst's own uncertainty (a `**Not sure:**` line for each distinct "I am not sure"). `report_check` fails if the body says "not sure" and the box has no such line.
- **M37, ranking:** the draft says, under the high-risk table, that the rank is money at stake, which grows with size, not how risky a segment is. `plan.md` method item 4.
- **M38 and M31, robustness and actions:** flags whose converged adjusted check does not hold, or reverses, are named in the draft's text. The skill says never to list them as holding "either way", to name the exceptions instead of claiming the actions rely only on robust flags, and to target exactly the flagged bins.
- **M30, who books a segment:** new `flag_composition.csv` (top market segment, channel, customer type and deposit type for each flagged segment) and `flag_overlap.csv` (how far the high-risk segments overlap). Both are shown in the draft. The skill allows an explanation only with a share from these files. The deposit table shows customer type again.
- **M29, the critic's input:** new `snapshot.py`, which the skill runs right before the critic. It copies `report.md` to `report_precritic.md` and refuses to overwrite it. New `check_run_log.py` check `precritic_snapshot` (now 14 checks): the snapshot was taken before the critic call and equals what the critic read.
- **Critic:** `critic.md` part 4 now also checks what the method failed to deliver (how many fits converged; adjusted checks that do not hold), that "Read this first" says as much as the body, how the ranking is read, and that explanations cite a share. These are the gaps behind M35–M38, which no critic in run A raised.

**Traceability**
- **M32, duplicates:** the definition is unchanged (the whole non-personal row; Lina's decision). The count on the analysed columns alone is written to `clean_log.json` and `overall.json` (`duplicate_rows_on_analysed_columns`) and stated in the report as a sensitivity check. On `hotels.csv` it is 37,181, against 31,980; this matches the audit of record's own count.
- **M33, model and currency:** `adjusted.csv` has a `model` column (logit, HC1, AME). `report_check` fails if a line outside a table gives an amount of money without the currency label.
- **M34, adr labels:** `0-50`, `>50-100`, `>100-150`, `>150-200`, `>200`, so that 50 < adr < 51 is covered. Counts are unchanged.

Tests: 163 passed (152 in agent-v3, plus 11 for M29, M33–M36 and M38).

**Smoke test** (`data/derived/variants/smoke.csv`; log `logs/runs/smoke-v4.jsonl`, run `results/smoke-20261206-1152/`; 6 minutes, $2.13): all 14 `check_run_log.py` checks passed, including the new `precritic_snapshot`: `snapshot.py` ran at call 21, the critic at call 22, and `report_precritic.md` equals what the critic read. `report_check` passed. "Read this first" has two `**Not sure:**` lines (M36). The one adjusted check (No Deposit, low-risk) **did not converge** even after the merge, and the report says "0 of 1 fits converged". The cause is the segment itself: the 69 bookings outside No Deposit are 68 Non Refund, all cancelled, and 1 Refundable, so the indicator almost separates the outcome, which merging control levels cannot fix. On 500 rows the 100-booking threshold also merges most control levels. This is the honest fallback Lina asked for: the count is reported, not hidden. One permission denial: the analyst tried an inline `python -c` command, which is not allowed, and went on without it. The critic raised 4 points: 4 accepted and fixed, 0 rejected, 0 still uncertain. Home paths were replaced by `~` in the log and `run_log_check.json` (M25).

**Still open, as known limits:** M25 (`run_log_check.json` copies denied commands with full paths), M26 (where the adjusted-check sentence and figure go in the draft), M27 ("Checks passed" before `report_check` has run).

## agent-v3 (fixes from the agent-v2 smoke test)
Each change fixes a mistake found in the `smoke-v2` run (M21, M22) or by the new tests written for them (M23, M24).

- **M21, segment counts:** the report gives the number of segments judged but not flagged, so high-risk + low-risk + not flagged + too small add up to the segments tested (`segments_not_flagged` in `overall.json`; the decision-rule sentence and the robustness table).
- **M22, deposit table:** one row per deposit type as recorded, before pooling, with `segment_level` naming the segment it belongs to. A pooled "Other" can no longer hide which type it is. Segments are still pooled.
- **M23, no flagged segment:** `adjusted.csv` always has its header, so the report draft and `report_check` no longer crash when nothing is flagged.
- **M24, hypothesis not testable:** the report draft no longer crashes when a hypothesis column is missing (bookings counts were stored as "389.0").

Tests: 133 passed (129 in agent-v2, plus 4 for M21 to M24, which run the whole pipeline on a toy file).

**Open, to fix after run A** (Lina's decision; none changes a number or verdict): M25 (`check_run_log.py` copies denied commands, with full paths, into `run_log_check.json`), M26 (adjusted-check sentence and figure always under "High-risk segments"), M27 ("Checks passed" asks for the `report_check` result before it has run).

**Smoke test** (`data/derived/variants/smoke.csv`; log `logs/runs/smoke-v3.jsonl`, run `results/smoke-20261205-2304/`): all 13 `check_run_log.py` checks passed, `report_check` passed. One permission denial: the critic tried a shell loop (`cd … && for f in …; do echo …`) that is not an allowed command, and read the same files with Read instead. The fixes show in the run: "43 segments tested: 0 high-risk, 1 low-risk, 3 not flagged, 39 too small to judge", which adds up (M21); the deposit table has separate rows for No Deposit (430), Non Refund (68, 100.0%) and Refundable (1), the last two marked as pooled into "Other" (M22). The critic raised 7 points: 7 accepted and fixed, 0 rejected, 0 still uncertain. Home paths and the user name (in the log, and in `run_log_check.json`, which copies the denied command) were replaced by `~` and `<user>` before the commit.

## agent-v2 (fixes from the agent-v1 smoke test)
Each change fixes a mistake found in the `smoke-v1` run (M16 to M19) or while building this version (M20).

- **M16, adjusted check that did not converge:** reported as "not estimable (model did not converge)" (or "not estimable (no confidence interval)"), with no estimate in the report cell, instead of "-67.1 pp [+nan, +nan]; holds: no (CI includes 0)". `model.holds_when_adjusted()`, `draft_report.adjusted_cell()`.
- **M16, paths:** results files and printed output give paths relative to the project (or starting with `~` outside it), never the full home path. `common.rel_path()`, used by `validate`, `clean`, `pipeline`, `contract suggest`, `model` and `draft_report`.
- **M17, characteristic pooled into one level:** "not analysable", left out of `segments.csv` and of the number of segments tested, and listed with its reason in `overall.json` and under "Data used".
- **M18, critic answers:** "Accepted and fixed" only if the flagged content itself changed; a note next to unchanged content is "Still uncertain" (`SKILL.md` step 8 and the draft's instruction).
- **M19, the checker's code:** the analyst may not read `report_check.py`, only its output. `SKILL.md`; `run_headless.sh` blocks the Read; new `check_run_log.py` check `checker_not_read` (now 13 checks).
- **M20, re-checking a redacted log:** `check_run_log.py` expands `~` in paths, so the committed logs (home folder written as `~`) can be checked again.

Tests: 129 passed (114 in agent-v1, plus 15 for M16, M17 and M19).

**Smoke test** (`data/derived/variants/smoke.csv`; log `logs/runs/smoke-v2.jsonl`, run `results/smoke-20261205-2244/`): all 13 `check_run_log.py` checks passed, no permission denials, `report_check` passed. Each fix shows in the run: the adjusted-check cell reads "not estimable (model did not converge)" (M16); no results file contains the home path (M16; only the log needed redaction); `arrival_month` is listed as not analysable and 43 segments are counted (M17); the analyst answered C1 "Still uncertain" because the flagged rate itself was unchanged (M18); the analyst did not read `report_check.py` (M19). The critic raised 10 points: 8 accepted and fixed, 0 rejected, 2 still uncertain.

## agent-v1 (step 3)
The first complete agent: one command, `/analyze-cancellations <csv> [interactive]`.

**What it contains**
- **Analyst:** `.claude/skills/analyze-cancellations/SKILL.md`. It maps the columns, writes `assumptions.md` before any analysis, runs the deterministic tools in `src/cancel_agent/`, writes the plain-English parts of the report, calls the critic, answers every criticism (accepted and fixed / rejected / still uncertain) in one round, and runs `report_check`.
- **Critic:** `.claude/agents/critic.md`, a sub-agent with a fresh context and a fixed brief (the run folder only). It audits `report.md` line by line, recomputes the key numbers with its own code (`critic_recompute.py`, non-personal columns only), checks consistency and sense, and writes `critic_review.md` itself.
- **Report:** a "Read this first" box (critic counts and every still-uncertain point), `[Uncertain: Cn]` labels next to affected findings, and a Critic review table with the disclaimer that the responses were made by the agent, not a person. `report_check` enforces all of it.
- **Protection and logging:** `.claude/settings.json` denies Edit/Write under `data/raw/`; `agents/run_headless.sh` logs the prompt, model and every event, and blocks reads of development files; `tests/check_run_log.py` checks each run's log (critic called with the fixed brief, critic wrote its own review, no development files read, source file unchanged, `assumptions.md` first, `report_check` passed).
- **Tools (from step 2):** validate, clean, segments, adjusted check, deduplicated robustness run, report draft, `report_check`; `contract.py suggest` now also lists the values of short, non-personal columns (`distinct_values`).

**Mistakes that shaped it**
- M5, M6 (Wilson interval ends, ±10 pp boundary): exact interval ends and a tolerance in the decision rule; unit tests.
- M7 (development instructions leaking into runs): `CLAUDE.md` split by context; the do-not-read rules in the skill, critic and runner; `check_run_log.py`.
- M8 (parking as leakage): parking excluded; the critic treats any 0% or 100% segment with n ≥ 400 as a leakage suspect.
- M9 (silent omissions): every unused column is listed in the report, and `report_check` requires it.
- M10 (causal framing): no DAG; causal verbs flagged by `report_check` and the critic.
- M11 (outcome exempt by name): the outcome is exempt from leakage patterns by its role only.
- M12 (theory rule mismatch): the theory verdict follows `plan.md`, with a test of all 25 combinations.
- M13, M14 (critic not independent enough; run could read the answer key): the fixed brief, the critic writing its own review, and the wider do-not-read list.
- M15 (headless writes refused under a path with a trailing space): project folder renamed.

**Smoke test** (`data/derived/variants/smoke.csv`, 500 rows; log `logs/runs/smoke-v1.jsonl`, run `results/smoke-20261205-2221/`): all 12 `check_run_log.py` checks passed, no permission denials; `report_check` passed; the critic's recomputation matched every count. Attempt 1 (`logs/runs/smoke-v1-attempt1.jsonl`, `results/smoke-20261205-2151/`) is kept as the evidence for M15. Home paths are replaced by `~` in all logs and results.

## agent-v0 (baseline, step 4)
The baseline every later version is compared with: a bare prompt, with none of this project's instructions, skill, critic, data contract or tools. Tagged after agent-v3 in time, but it is version 0 in the comparison.

- **Prompt** (`agents/v0_prompt.md`): the business question and "Analyse the cancellation drivers in this CSV." The runner adds one line, `CSV: hotels.csv`.
- **How it is kept bare** (`agents/run_v0.sh`): `--safe-mode` (no CLAUDE.md, skills, plugins of ours, hooks, MCP servers or custom agents); a new folder outside the repo holding only a copy of the CSV; tools Read, Write, Edit, Glob, Grep and Bash (python only), so no sub-agents and no web; python from a separate venv outside the repo (`agents/v0_requirements.txt`: pandas, numpy, statsmodels, matplotlib, at the project's versions).
- **Probe** (`logs/runs/v0-hotels-probe.jsonl`): the same flags with a one-word prompt. Loaded: those 6 tools, no MCP servers, skills or slash commands, only Claude Code's built-in agents (unusable without the Agent tool) and built-in plugins; no tool call touched the project.

**Run on `data/raw/hotels.csv`** (log `logs/runs/v0-hotels.jsonl`, output `results/v0-hotels/`): 1.5 minutes, $0.32. The same isolation as the probe; no tool call touched the project; the CSV copy was unchanged. One permission denial (a shell heredoc to write a script; it used Write instead). It produced a 953-word answer in the chat (5 sections: drivers ranked, one ranked driver called a data artefact, actions, caveats) and 3 analysis scripts, with no report file, critic or checks, and with causal wording ("drives", "cause"). The answer and scripts are saved from the log (M28). Scoring against the test suite comes in step 6.
