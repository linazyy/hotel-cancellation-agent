"""Rebuild the report the critic audited, from a headless run's log (M29).

agent-v3 did not keep a copy of report.md before the critic read it: the analyst edits report.md
in place after the critic. The log records every tool call, so the pre-critic report can be
rebuilt in two independent ways:

  A. the analyst's report.md as of the critic call: its last Write before the critic's Agent call,
     plus any Edit between that Write and the call, in order;
  B. what the critic received: the result of each critic Read of report.md (line numbers removed).

As a check on A, the analyst's Edits after the critic call are replayed on A and the result is
compared with the final report.md in the run folder.

Usage:
  .venv/bin/python tests/rebuild_precritic.py logs/runs/<label>.jsonl results/<run>

Writes RUN/report_precritic.md (from A, only if A and B match) and RUN/report_precritic.json.
Reads the log and the run folder; changes no other file.
"""
import json
import re
import sys
from pathlib import Path


def is_report(path, run):
    return path.replace("\\", "/").endswith(f"{run.name}/report.md")


def tool_uses(events):
    for i, e in enumerate(events):
        if e.get("type") == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use":
                    yield i, e.get("parent_tool_use_id"), c


def tool_results(events):
    out = {}
    for e in events:
        if e.get("type") == "user":
            content = e["message"].get("content", [])
            if isinstance(content, list):
                for c in content:
                    if c.get("type") == "tool_result":
                        out[c["tool_use_id"]] = c.get("content")
    return out


def apply_edit(text, inp):
    old, new = inp["old_string"], inp["new_string"]
    if inp.get("replace_all"):
        if old not in text:
            raise ValueError("old_string not found")
        return text.replace(old, new)
    if text.count(old) != 1:
        raise ValueError(f"old_string found {text.count(old)} times")
    return text.replace(old, new, 1)


def strip_read(result):
    """Turn a Read result (cat -n format) back into the file's text."""
    if isinstance(result, list):
        result = "".join(c.get("text", "") for c in result if c.get("type") == "text")
    result = re.split(r"\n*<system-reminder>", result)[0]
    lines = []
    for line in result.split("\n"):
        m = re.match(r"^\s*(\d+)\t(.*)$", line, re.S)
        if not m:
            raise ValueError(f"unexpected line in Read result: {line[:60]!r}")
        lines.append((int(m.group(1)), m.group(2)))
    if [n for n, _ in lines] != list(range(1, len(lines) + 1)):
        raise ValueError("Read result is not a full, contiguous read")
    return "\n".join(t for _, t in lines)


def main(log_path, run_dir):
    log, run = Path(log_path), Path(run_dir)
    events = [json.loads(line) for line in log.open()]
    uses = list(tool_uses(events))
    results = tool_results(events)

    critic_calls = [(i, c) for i, p, c in uses if p is None and c["name"] == "Agent"]
    if len(critic_calls) != 1:
        sys.exit(f"expected one critic call, found {len(critic_calls)}")
    call_i, call = critic_calls[0]

    # Writes to report.md by any route other than Write/Edit would make A incomplete.
    other = [i for i, p, c in uses if p is None and c["name"] not in ("Write", "Edit", "Read")
             and "report.md" in json.dumps(c["input"]) and "report_check" not in json.dumps(c["input"])]

    analyst = [(i, c) for i, p, c in uses if p is None and c["name"] in ("Write", "Edit")
               and is_report(c["input"]["file_path"], run)]
    before = [(i, c) for i, c in analyst if i < call_i]
    after = [(i, c) for i, c in analyst if i > call_i]
    last_write = max(k for k, (i, c) in enumerate(before) if c["name"] == "Write")
    text_a = before[last_write][1]["input"]["content"]
    for i, c in before[last_write + 1:]:
        text_a = apply_edit(text_a, c["input"])

    critic_reads = [c for i, p, c in uses if p == call["id"] and c["name"] == "Read"
                    and is_report(c["input"]["file_path"], run)]
    texts_b = [strip_read(results[c["id"]]) for c in critic_reads]

    replay = text_a
    for i, c in after:
        replay = apply_edit(replay, c["input"])
    final = (run / "report.md").read_text()

    norm = lambda t: t.rstrip("\n")
    summary = {
        "log": str(log), "run": str(run),
        "critic_call_event": call_i,
        "analyst_writes_edits_before_critic": [i for i, _ in before],
        "analyst_edits_after_critic": [i for i, _ in after],
        "other_tool_calls_naming_report_md": other,
        "critic_reads_of_report": len(critic_reads),
        "critic_read_params": [{k: v for k, v in c["input"].items() if k != "file_path"} for c in critic_reads],
        "A_chars": len(text_a), "A_lines": len(norm(text_a).split("\n")),
        "A_equals_B": [norm(text_a) == norm(b) for b in texts_b],
        "replay_of_fixes_equals_final_report": norm(replay) == norm(final),
    }
    ok = texts_b and all(summary["A_equals_B"]) and summary["replay_of_fixes_equals_final_report"] and not other
    summary["matched"] = bool(ok)
    if ok:
        header = (f"<!-- Rebuilt by tests/rebuild_precritic.py from {log.name}: the report as the critic read it "
                  f"(log event {call_i}). Not written by the agent. -->\n")
        (run / "report_precritic.md").write_text(header + text_a)
        summary["written"] = str(run / "report_precritic.md")
    (run / "report_precritic.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
