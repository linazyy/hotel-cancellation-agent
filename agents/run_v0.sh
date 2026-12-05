#!/usr/bin/env bash
# agent-v0, the baseline: the bare prompt in agents/v0_prompt.md, with none of this project's
# instructions, skill, critic, contract or tools. Run headless and logged like the other versions.
#
#   CLAUDE_BIN=/path/to/claude agents/run_v0.sh <csv> [label]          # the real run
#   CLAUDE_BIN=/path/to/claude agents/run_v0.sh --probe <csv> [label]  # one-word reply: shows what loads
#
# How it is kept bare:
#   1. --safe-mode: no CLAUDE.md, skills, plugins, hooks, MCP servers, custom agents or commands
#      (login, model choice and permissions still work);
#   2. it runs in a new folder OUTSIDE the repo that holds only a copy of the CSV, so the project's
#      CLAUDE.md, .claude/ and src/ are not even nearby, and the file tools stay in that folder;
#   3. --tools: Read, Write, Edit, Glob, Grep and Bash only (no Agent/Task, so no sub-agents; no web);
#      Bash may run only python, from a separate venv OUTSIDE the repo ($V0_VENV, default ~/.venvs/hotel-v0,
#      built from agents/v0_requirements.txt: pandas, numpy, statsmodels, matplotlib only), so python's own
#      location does not point into this project;
#   4. afterwards the init event (tools, skills, agents, MCP servers, plugins) and every tool call
#      are checked for anything of this project.
# Writes logs/runs/<label>.jsonl and <label>.prompt.txt; copies what the run wrote to results/<label>/.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO="$PWD"

PROBE=0
if [ "${1:-}" = "--probe" ]; then PROBE=1; shift; fi
CSV="${1:?usage: run_v0.sh [--probe] <csv> [label]}"
NAME="$(basename "$CSV")"
LABEL="${2:-v0-$(basename "$CSV" .csv)}"
[ "$PROBE" = 1 ] && LABEL="$LABEL-probe"
CLAUDE="${CLAUDE_BIN:-claude}"
V0_VENV="${V0_VENV:-$HOME/.venvs/hotel-v0}"
[ -x "$V0_VENV/bin/python" ] || { echo "no venv at $V0_VENV: see agents/v0_requirements.txt"; exit 1; }
MODEL="claude-opus-5-5"
LOG="logs/runs/$LABEL.jsonl"
mkdir -p logs/runs

WORK="$(mktemp -d "${TMPDIR:-/tmp}/v0-run.XXXXXX")"     # outside the repo; removed at the end
cp "$CSV" "$WORK/$NAME"
HASH_BEFORE="$(shasum -a 256 "$WORK/$NAME" | cut -d' ' -f1)"

if [ "$PROBE" = 1 ]; then
  PROMPT="Reply with the single word OK. Do not use any tool."
else
  PROMPT="$(cat agents/v0_prompt.md)

CSV: $NAME"
fi

{
  echo "prompt: $PROMPT"
  echo "model: $MODEL"
  echo "claude_code: $("$CLAUDE" --version)"
  echo "mode: safe-mode, own folder outside the repo, tools Read/Write/Edit/Glob/Grep/Bash(python)"
  echo "python: $("$V0_VENV/bin/python" --version 2>&1), venv outside the repo (agents/v0_requirements.txt)"
  echo "started: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
} > "logs/runs/$LABEL.prompt.txt"

( cd "$WORK" && PATH="$V0_VENV/bin:$PATH" VIRTUAL_ENV="$V0_VENV" "$CLAUDE" -p "$PROMPT" \
    --model "$MODEL" \
    --safe-mode \
    --strict-mcp-config \
    --disable-slash-commands \
    --tools "Read,Write,Edit,Glob,Grep,Bash" \
    --permission-mode dontAsk \
    --allowedTools "Read,Write,Edit,Glob,Grep,Bash(python *),Bash(python3 *)" \
    --output-format stream-json --verbose \
  > "$REPO/$LOG" ) || echo "claude exited with status $?"
echo "finished: $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "logs/runs/$LABEL.prompt.txt"

HASH_AFTER="$(shasum -a 256 "$WORK/$NAME" | cut -d' ' -f1)"
[ "$HASH_BEFORE" = "$HASH_AFTER" ] && echo "CSV copy unchanged" || echo "WARNING: the run changed its copy of the CSV"

if [ "$PROBE" = 0 ]; then
  mkdir -p "results/$LABEL"
  ( cd "$WORK" && find . -type f ! -name "$NAME" | while IFS= read -r f; do
      mkdir -p "$REPO/results/$LABEL/$(dirname "$f")"; cp "$f" "$REPO/results/$LABEL/$f"; done )
  # v0 may answer only in the chat and write its scripts outside its folder (M28): save the final answer
  # and the last version of every file it wrote with the Write tool, both taken from the log
  .venv/bin/python - "$LOG" "results/$LABEL" <<'EOF'
import json, sys
from pathlib import Path
evs = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]
out = Path(sys.argv[2])
res = next((e for e in reversed(evs) if e.get("type") == "result"), {})
(out / "answer.md").write_text((res.get("result") or "").rstrip("\n") + "\n")
writes = {}
for e in evs:
    for b in (e.get("message") or {}).get("content", []) if e.get("type") == "assistant" else []:
        if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Write":
            writes[b["input"]["file_path"]] = b["input"]["content"]
for p, text in writes.items():
    if not (out / Path(p).name).exists():
        (out / Path(p).name).write_text(text)
print(f"saved answer.md and {len(writes)} written file(s) from the log")
EOF
  echo "copied what the run wrote to results/$LABEL/"
fi
rm -rf "$WORK"

# what loaded, and whether anything of this project was touched
.venv/bin/python - "$LOG" <<'EOF'
import json, sys
evs = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]
init = next((e for e in evs if e.get("subtype") == "init"), {})
for k in ("model", "permissionMode", "tools", "mcp_servers", "agents", "skills", "slash_commands", "plugins"):
    print(f"{k}: {init.get(k)}")
project = ("hotel-cancellation-agent", "cancel_agent", "CLAUDE.md", "plan.md", "data-contract", "analyze-cancellations")
hits = [json.dumps(b.get("input"))[:150] for e in evs if e.get("type") == "assistant"
        for b in (e.get("message") or {}).get("content", []) if isinstance(b, dict) and b.get("type") == "tool_use"
        and any(p in json.dumps(b.get("input")) for p in project)]
print(f"tool calls touching this project: {len(hits)}")
for h in hits:
    print("   ", h)
res = next((e for e in reversed(evs) if e.get("type") == "result"), {})
print(f"result: {res.get('subtype')}, permission denials: {len(res.get('permission_denials', []))}, "
      f"cost ${res.get('total_cost_usd', 0):.2f}")
EOF
