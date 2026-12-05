#!/usr/bin/env bash
# Run /analyze-cancellations with no person at the keyboard, logging every step, then check the log.
#
#   CLAUDE_BIN=/path/to/claude agents/run_headless.sh <csv> [label]
#
# CLAUDE_BIN: the claude program (default: `claude` on PATH). Set it in your shell; it is never
# written into the repo. Writes:
#   logs/runs/<label>.prompt.txt  the prompt, the model and the Claude Code version
#   logs/runs/<label>.jsonl       every event of the session (the init event records the model)
# then runs tests/check_run_log.py on the log and the run folder.
set -euo pipefail
cd "$(dirname "$0")/.."

CSV="${1:?usage: run_headless.sh <csv> [label]}"
STEM="$(basename "$CSV" .csv)"
LABEL="${2:-$STEM-$(date +%Y%m%d-%H%M)}"
CLAUDE="${CLAUDE_BIN:-claude}"
MODEL="claude-opus-5-5"
PROMPT="/analyze-cancellations $CSV"
LOG="logs/runs/$LABEL.jsonl"
mkdir -p logs/runs

# Development files a run must never read (run isolation, guard 1 at the harness level),
# and the report checker's code: the analyst uses only its output (M19).
DENY_READ="Read(plan.md),Read(mistakes.md),Read(CHANGELOG.md),Read(data/README.md),\
Read(data/derived/variants/manifest.json),Read(tests/**),Read(docs/course/**),\
Read(results/reference/**),Read(src/cancel_agent/report_check.py)"

{
  echo "prompt: $PROMPT"
  echo "model: $MODEL"
  echo "claude_code: $("$CLAUDE" --version)"
  echo "started: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
} > "logs/runs/$LABEL.prompt.txt"

MARK="$(mktemp)"   # run folders newer than this file belong to this run
"$CLAUDE" -p "$PROMPT" \
  --model "$MODEL" \
  --output-format stream-json --verbose \
  --permission-mode dontAsk \
  --allowedTools "Read,Write,Edit,Glob,Grep,Agent,Bash(.venv/bin/python *)" \
  --disallowedTools "$DENY_READ" \
  > "$LOG" || echo "claude exited with status $?"
echo "finished: $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "logs/runs/$LABEL.prompt.txt"

RUN="$(find results -maxdepth 1 -type d -name "$STEM-*" -newer "$MARK" | sort | tail -1)"
rm -f "$MARK"
if [ -z "$RUN" ]; then
  echo "no run folder results/$STEM-* was created"; exit 1
fi
echo "run folder: $RUN"
.venv/bin/python tests/check_run_log.py "$LOG" "$RUN"
