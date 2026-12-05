# A cancellation-analysis agent for hotel revenue managers

Individual AI Project, 20595 Business Analytics (Bocconi). Lina Zhang. Built with Claude Code.

## What the project is

**Business question:** *Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?*

**The user** I built it for is a hotel revenue manager who is not technical: they export bookings from their property management system as a CSV, type one command and read one report.

**The agent** maps the file's columns to a standard set, drops personal data and columns recorded after the outcome, computes cancellation rates by segment with deterministic Python tools, tests a short theory (more uncertainty, more cancellation; more commitment, less), and writes a report with actions framed as tests. A separate critic sub-agent audits that report before it is final. The development case is `data/raw/hotels.csv`: Antonio, N., Almeida, A. & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief 22.

I set out the method and every analysis choice in [plan.md](plan.md).

## Where to find each requirement

| Requirement | Where |
|---|---|
| Code of the agent | the analyst [`.claude/skills/analyze-cancellations/SKILL.md`](.claude/skills/analyze-cancellations/SKILL.md), the critic [`.claude/agents/critic.md`](.claude/agents/critic.md), the tools [`src/cancel_agent/`](src/cancel_agent/), the runners [`agents/`](agents/) |
| README | this file |
| Error analysis | [mistakes.md](mistakes.md): (1) how the agent's results are checked, (2) the mistake log, (3) the analysis |
| Reflection | [reflection.md](reflection.md) |

## The hotel case: results

The agent's report on `hotels.csv` (run A): **TODO: link to `results/<run A>/report.md`**.

- TODO: key finding 1.
- TODO: key finding 2.
- TODO: key finding 3.
- TODO: key finding 4 (optional).

**v0 against the final agent:** TODO, from [`results/version_scores.csv`](results/version_scores.csv).

## What I constructed, and why

### The analyst–critic pair (brief, idea 9)

The analyst writes the report; a critic audits it. I wanted the audit to be worth something, and it is only if the analyst cannot shape it, so I built the critic to be independent:

- **Fixed brief:** the analyst calls it with exactly `Audit the run in results/<run>/.` and nothing else, so it cannot steer the audit. The run-log check verifies the brief word for word.
- **Writes its own review:** the critic writes `critic_review.md` itself, never the analyst, so no criticism can be softened or dropped unseen. The log check verifies who wrote it.
- **Line by line:** every line of the report with a number or a claim gets a row: text, source, verdict.
- **Its own recomputation:** it recomputes the key numbers (rows, overall rate, every flagged segment) with its own code on the source file, without reading the pipeline's code, so a bug in the tools would show as a difference.
- **Consistency and sense:** segment sizes add up, rates sit inside their intervals, each number is the same everywhere; the report answers the question, conclusions follow from the verdicts, limits are stated, actions are testable.

**The analyst's answers.** The analyst answers every point *accepted and fixed*, *rejected* (with the evidence) or *still uncertain*, in one round. I allow "accepted and fixed" only if the flagged content itself changed (M18). Uncertain points go to a **Read this first** box at the top of the report and are labelled next to each finding they affect, so the manager sees them before acting.

**My judging of the critic.** For run A and the traps V1–V4, I judge each critic point (holds / partly / does not hold, how I checked) **before** reading the analyst's answer, so the analyst's reply cannot bias me. I also have run A audited by the same critic in a **separate session** (`claude -p --agent critic`), to see whether the built-in critic missed anything, with no analyst involved.

### The rest, each with its reason

- **Data contract** ([docs/data-contract.md](docs/data-contract.md)): a fixed set of standard fields with synonyms, plus leakage and personal-data rules. *Why:* the agent must work on another hotel's export, not just this file, and I did not want the rules to depend on the model's judgement in the moment.
- **Deterministic tools** ([src/cancel_agent/](src/cancel_agent/)): every number comes from Python; the model never computes one. *Why:* I wanted numbers that can be recomputed and tested, the same every time.
- **`report_check`:** fails a report if a number is not in the run's files, if causal wording is used, if a required part is missing or if a critic point is unanswered. The analyst may use its output but not read its code (M19). *Why:* the report cannot drift from the computed results, and the agent cannot write to pass the check.
- **Run-log check** ([tests/check_run_log.py](tests/check_run_log.py)): reads the log of every headless run. *Why:* to verify what the agent actually did (the critic's brief and independence, no development files read, the raw data untouched, `assumptions.md` written before any analysis), not what it says it did.
- **Traps V1–V4** ([tests/make_variants.py](tests/make_variants.py), scored by [tests/score_run.py](tests/score_run.py)): renamed columns and a different outcome coding; a missing deposit column; a leakage column under an innocent name; fake guest names and emails. *Why:* to test reuse on files that differ from the development case in the ways a real export would.
- **Isolated v0** ([agents/run_v0.sh](agents/run_v0.sh)): the baseline runs with Claude Code's safe mode, in a folder outside the repo, with no sub-agents and its own Python environment; a probe confirms nothing of the project loads. *Why:* the comparison measures what my design adds only if the baseline cannot borrow any of it.

## How the results were checked

I checked the results in layers, each against something independent of the agent: my design reviews; unit and golden tests; a reference script that shares no code with the tools; a hand-written table for every theory verdict; `report_check` on every report; a check of every headless run's log; the critic; smoke runs; a tools-only dry run on the full file; and an isolation probe for the baseline. Still to come: run A against the reference and my hand check in Excel, my judging of the critic, and the traps V1–V4. All of it, with what each check found, is in [mistakes.md](mistakes.md), section 1.

## How it was built

I built it step by step with Claude Code, following [plan.md](plan.md), with a checkpoint for my approval after each step ([CLAUDE.md](CLAUDE.md) makes that a rule).

1. **Plan and data contract:** the user, question, theory, method and decision rule; the standard fields and the leakage and personal-data rules.
2. **Tools and tests:** the deterministic Python pipeline, `report_check`, an independent reference script, unit and golden tests.
3. **The agent:** the analyst skill, the critic, raw-data protection and a headless runner that logs and checks every run; then smoke tests on a 500-row sample.
4. **The baseline:** a bare prompt, isolated from everything above.

Each version fixes mistakes I found in the one before ([CHANGELOG.md](CHANGELOG.md); git tags):

| Version | What it is | Why it changed |
|---|---|---|
| `agent-v0` | a bare prompt: the business question and "Analyse the cancellation drivers in this CSV" | the baseline every version is compared with |
| `agent-v1` | the skill, the critic, the tools, the protection and the runner | first complete agent |
| `agent-v2` | fixes M16–M20 | its smoke run showed an unusable adjusted estimate labelled as a finding, a whole-file "segment", a critic point marked fixed when it was not, and the analyst reading the checker's code |
| `agent-v3` | fixes M21–M24 | its smoke run showed segment counts that did not add up and a pooled deposit level hiding which type it was; the tests for these exposed two crashes |

I found some of the most important problems in my own design reviews, not with a test: Claude skipping a checkpoint (M2), development instructions leaking into the agent's runs (M7), a causal diagram in a descriptive analysis (M10), a theory rule that scored a mixed result as support (M12), and a critic that was not independent enough (M13). They are in [mistakes.md](mistakes.md), section 1.1.

I used a separate Claude chat for guidance and review during the project.

## Limits

- **Contract fields only.** The agent analyses only the characteristics in the data contract; other columns of a manager's file are listed, not analysed.
- **Associations, not causes.** The design is descriptive; flags are leads to test, and the actions are framed as experiments.
- **Same-model critic.** The critic is independent in context and brief, not in model: it can share the analyst's blind spots. My judging of its points and the separate-session audit are my checks on it.
- **The critic responses are the agent's own judgement.** "Accepted and fixed" or "rejected" is the analyst's decision, not mine; the report says so in its Critic review section.

## How the agent works and how to run it

```
/analyze-cancellations <csv> [interactive]
  1. map the columns; drop personal data; exclude leakage      -> mapping.json, assumptions.md
  2. Python tools                                              -> validate, clean, segments, adjusted check,
                                                                  run without duplicates, report draft
  3. the analyst writes the plain-English parts                -> report.md
  4. the critic audits the run folder                          -> critic_review.md
  5. the analyst answers every point, one round
  6. report_check                                              -> report_check.json
```

- **Interactively:** open Claude Code in this folder and type `/analyze-cancellations data/raw/<file>.csv` (add `interactive` to confirm the column mapping first). The report is in `results/<file>-<date>-<time>/report.md`.
- **Headless, logged and checked:** `CLAUDE_BIN=/path/to/claude agents/run_headless.sh <csv> [label]` writes `logs/runs/<label>.jsonl` and runs the log check.

## Repository map

| Path | What it is |
|---|---|
| `plan.md` | user, question, theory, method, every analysis choice |
| `mistakes.md` | how results are checked, the mistake log and the error analysis |
| `reflection.md` | my reflection |
| `CHANGELOG.md` | what changed in each agent version |
| `CLAUDE.md` | the rules Claude Code follows here, split into always / building / during a run |
| `.claude/skills/analyze-cancellations/` | the analyst |
| `.claude/agents/critic.md` | the critic |
| `.claude/settings.json` | blocks edits and writes under `data/raw/` |
| `src/cancel_agent/` | the deterministic tools |
| `docs/data-contract.md` | standard fields, synonyms, leakage and personal-data rules |
| `data/raw/hotels.csv`, `data/README.md` | the development dataset (never modified) and every column described |
| `data/derived/` | rebuilt by scripts, not in git |
| `results/<run>/` | one folder per run; `results/reference/` the independent reference numbers; `results/version_scores.csv` the scores per version |
| `logs/runs/` | the log of every headless run (home paths replaced by `~`) |
| `agents/` | the headless runner and the isolated v0 baseline |
| `tests/` | unit and golden tests, the reference, the log check, the trap builder and the scorer |

## How to reproduce

Python 3.14 and Claude Code (built with 2.1.337, model `claude-opus-5-5`).

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q                       # tests
.venv/bin/python tests/reference.py                 # independent reference -> results/reference/
.venv/bin/python tests/make_variants.py             # smoke sample and traps V1-V4 (seed 20595)
CLAUDE_BIN=/path/to/claude agents/run_headless.sh data/raw/hotels.csv <label>   # a logged agent run
CLAUDE_BIN=/path/to/claude agents/run_v0.sh data/raw/hotels.csv v0-hotels        # the baseline (venv: agents/v0_requirements.txt)
.venv/bin/python tests/score_run.py results/<run> <hotels|V1|V2|V3|V4> <version> --append
```

The tools are deterministic: the same file and mapping give the same numbers. The model's own choices (the mapping, the wording, the critic's points) can differ between runs; each run records them in its folder and its log.
