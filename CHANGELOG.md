# Changelog

Each version of the agent gets an entry and a git tag. Mistakes are described in [mistakes.md](mistakes.md).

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
