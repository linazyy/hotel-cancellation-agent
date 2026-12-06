"""Readable transcript of a headless run's session log.

Usage: .venv/bin/python tests/export_transcript.py logs/runs/<label>.jsonl [--max-chars N]
Writes logs/runs/<label>.transcript.md next to the log. The log itself is not changed.

- Every assistant message, tool call, tool result and permission denial, in order. Events from the
  critic sub-agent are marked [critic].
- Long tool inputs and results are cut at --max-chars (default 4000), always with a visible marker that
  gives the number of characters left out; the full text is in the JSONL log.
- The home folder and the user name are replaced by ~ and <user>, and the script stops if either, or
  an email address other than the commit attribution, is still in the output.
"""
import argparse
import getpass
import json
import os
import re
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
ALLOWED_EMAILS = {"noreply@anthropic.com"}


def cut(text, limit, log_name):
    text = str(text)
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n… [cut: {len(text) - limit:,} more characters; full text in {log_name}]"


def block(text):
    fence = "````" if "```" in text else "```"
    return f"{fence}\n{text}\n{fence}"


def tool_input(name, inp, limit, log_name):
    if name == "Bash":
        body = inp.get("command", "")
        desc = inp.get("description")
        return (f"*{desc}*\n\n" if desc else "") + block(cut(body, limit, log_name))
    if name in ("Read", "Glob", "Grep"):
        return block(json.dumps(inp, ensure_ascii=False))
    if name == "Write":
        return f"`{inp.get('file_path')}`\n\n" + block(cut(inp.get("content", ""), limit, log_name))
    if name == "Edit":
        return (f"`{inp.get('file_path')}`\n\nold:\n" + block(cut(inp.get("old_string", ""), limit, log_name))
                + "\n\nnew:\n" + block(cut(inp.get("new_string", ""), limit, log_name)))
    return block(cut(json.dumps(inp, ensure_ascii=False, indent=1), limit, log_name))


def result_text(content):
    if isinstance(content, str):
        return content
    parts = []
    for c in content or []:
        if isinstance(c, dict) and c.get("type") == "text":
            parts.append(c["text"])
        elif isinstance(c, dict):
            parts.append(f"[{c.get('type')} block]")
    return "\n".join(parts)


def export(log, limit):
    events = [json.loads(line) for line in log.open()]
    names = {}
    out = []
    prompt_file = log.with_suffix(".prompt.txt")
    out.append(f"# Transcript: `{log.name}`\n")
    out.append("Exported by `tests/export_transcript.py` from the session log. Long inputs and results are cut, "
               f"with a marker; the full text is in `{log.name}`.\n")
    if prompt_file.exists():
        out.append(block(prompt_file.read_text().strip()) + "\n")
    for e in events:
        typ, sub = e.get("type"), e.get("subtype")
        who = "[critic] " if e.get("parent_tool_use_id") else ""
        if typ == "system" and sub == "init":
            out.append(f"**Session start.** Model `{e.get('model')}`, working folder `{e.get('cwd')}`, "
                       f"permission mode `{e.get('permissionMode')}`.\n")
        elif typ == "system" and sub == "permission_denied":
            out.append(f"**{who}Permission denied:**\n\n" + block(cut(json.dumps(e, ensure_ascii=False), limit, log.name)) + "\n")
        elif typ == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "text" and c["text"].strip():
                    out.append(f"### {who}Assistant\n\n{c['text'].strip()}\n")
                elif c.get("type") == "tool_use":
                    names[c["id"]] = c["name"]
                    label = c["name"]
                    if c["name"] in ("Task", "Agent"):
                        label += f" (sub-agent `{c['input'].get('subagent_type')}`)"
                    out.append(f"#### {who}Tool call: {label}\n\n" + tool_input(c["name"], c["input"], limit, log.name) + "\n")
        elif typ == "user":
            content = e["message"].get("content")
            if isinstance(content, str):
                out.append(f"### {who}Prompt\n\n" + block(cut(content, limit, log.name)) + "\n")
                continue
            for c in content or []:
                if isinstance(c, dict) and c.get("type") == "tool_result":
                    tag = " (error)" if c.get("is_error") else ""
                    out.append(f"#### {who}Result of {names.get(c.get('tool_use_id'), 'tool')}{tag}\n\n"
                               + block(cut(result_text(c.get("content")), limit, log.name)) + "\n")
                elif isinstance(c, dict) and c.get("type") == "text":
                    out.append(f"### {who}Prompt\n\n" + block(cut(c["text"], limit, log.name)) + "\n")
        elif typ == "result":
            out.append(f"**Session end:** {sub}; {e.get('num_turns')} turns; "
                       f"{e.get('duration_ms', 0) / 60000:.1f} minutes; cost USD {e.get('total_cost_usd', 0):.2f}.\n")
    text = "\n".join(out)

    home, user = os.path.expanduser("~"), getpass.getuser()
    text = text.replace(home, "~").replace(user, "<user>")
    assert home not in text and user not in text, "personal path or user name left in the transcript"
    emails = set(EMAIL.findall(text)) - ALLOWED_EMAILS
    assert not emails, f"email address in the transcript: {len(emails)} found"
    dest = log.with_name(log.stem + ".transcript.md")
    dest.write_text(text)
    print(f"{log}: {len(events)} events -> {dest} ({len(text):,} characters)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("logs", nargs="+", type=Path)
    ap.add_argument("--max-chars", type=int, default=4000)
    args = ap.parse_args()
    for log in args.logs:
        export(log, args.max_chars)


if __name__ == "__main__":
    main()
