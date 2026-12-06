"""Check a finished report against its run's files.

    .venv/bin/python src/cancel_agent/report_check.py <run_dir>

Fails (exit 1) if:
  1. a number in report.md does not appear (allowing for rounding and %) in a file
     the pipeline wrote in <run_dir>;
  2. causal phrasing is used, other than in a negated sentence ("does not cause");
  3. a required part is missing: the business question verbatim, Limits mentioning multiple
     comparisons, "Other columns in your data" naming every column that was neither used nor excluded;
  4. the critic's points are not all answered (see critic_problems): critic_review.md must exist;
     every ID in its "## Issues" table needs one row in the report's Critic review, with a response
     starting "Accepted and fixed", "Rejected" or "Still uncertain"; no invented IDs; the fixed
     disclaimer sentence; every still-uncertain ID named in "Read this first" and labelled
     [Uncertain: Cn] next to a finding elsewhere in the report;
  5. an <!-- ANALYST --> placeholder is left;
  6. a line outside a table gives revenue (a number of 1,000 or more on a line about revenue or money at risk)
     without the currency label on the same line (M33);
  7. the body says "not sure" but "Read this first" has no line starting "**Not sure:**" (M36).
Numbers in "Read this first" and "Critic review" may also come from the critic's files
(critic_review.md, critic_recompute.json); everywhere else only from the pipeline's files.
Writes <run_dir>/report_check.json.
"""
from __future__ import annotations

import json
import re
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import run_paths, unused_columns, write_json  # noqa: E402
from contract import BUSINESS_QUESTION  # noqa: E402
from draft_report import (CRITIC_DISCLAIMER, CRITIC_HEADING, CRITIC_RESPONSES,  # noqa: E402
                          NOT_SURE_PREFIX, OTHER_COLUMNS_HEADING, READ_FIRST_HEADING)

# files written by the pipeline (not by the language model) are the only trusted sources
PIPELINE_FILES = ["overall.json", "overall_dedup.json", "segments.csv", "segments_dedup.csv",
                  "hypotheses.csv", "hypotheses_dedup.csv", "adjusted.csv", "dedup_comparison.csv",
                  "deposit_composition.csv", "flag_composition.csv", "flag_overlap.csv",
                  "clean_log.json", "clean_log_dedup.json",
                  "validation.json", "source_check.json", "config.json", "mapping.json"]
# written by the critic: trusted only inside the two sections that report on the critic
CRITIC_FILES = ["critic_review.md", "critic_recompute.json"]
CRITIC_SECTIONS = (READ_FIRST_HEADING, CRITIC_HEADING)
ISSUE_ROW = re.compile(r"^\|\s*(C\d+)\s*\|(.*)$")

# a number not glued to a word (H1, tag-v1, fig2) or to a range ("181-365": both ends come from
# bin labels in segments.csv, so the first is checked and the second skipped); signs are ignored
NUM = re.compile(r"(?<![A-Za-z_./\d])(?<!\d-)(?<![A-Za-z]-)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![A-Za-z_\d])")
CAUSAL = re.compile(r"\b(causes?|caused|causing|leads? to|led to|drives?|driven by|driving|because of|"
                    r"results? in|due to|impact of|effect of|makes? (?:guests|customers|bookings) (?:to )?cancel|"
                    # verbs of change applied to cancellation; narrow on purpose so "CI lower bound" and the
                    # adjective in "associated with lower cancellation" pass
                    r"raises? (?:the )?cancell?ations?|(?<!with )(?<!a )(?<!to )lowers? (?:the )?cancell?ations?|"
                    r"rises with|falls with)\b",
                    re.IGNORECASE)
NEGATION = re.compile(r"\b(not|no|never|cannot|can't|doesn't|don't|isn't|aren't|without|nor)\b", re.IGNORECASE)
ALLOWED_TECHNICAL = re.compile(r"marginal effect of", re.IGNORECASE)


def allowed_numbers(run, files=PIPELINE_FILES) -> set[tuple[int, float]]:
    """(decimals, value) pairs that a report may quote, from the given run files."""
    vals: list[float] = []
    for name in files:
        p = run / name
        if p.exists():
            for m in NUM.finditer(p.read_text()):
                vals.append(float(m.group(0).replace(",", "")))
            # scientific notation and negatives in CSV/JSON
            for m in re.finditer(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", p.read_text()):
                try:
                    vals.append(abs(float(m.group(0))))
                except ValueError:
                    pass
    allowed = set()
    for v in vals:
        for d in range(0, 5):
            allowed.add((d, round(v, d)))
            allowed.add((d, round(v * 100, d)))
    return allowed


def section(text: str, heading: str) -> str | None:
    m = re.search(re.escape(heading) + r"[ \t]*\n(.*?)(?=\n## |\Z)", text, flags=re.S)
    return m.group(1) if m else None


def critic_issue_ids(run) -> list[str] | None:
    """IDs (C1, C2, ...) in the '## Issues' table of critic_review.md; None if the file is missing."""
    p = run / "critic_review.md"
    if not p.exists():
        return None
    issues = section(p.read_text(), "## Issues") or ""
    return [m.group(1) for line in issues.splitlines() if (m := ISSUE_ROW.match(line.strip()))]


def critic_problems(run, text: str) -> list[str]:
    probs = []
    crit, first = section(text, CRITIC_HEADING), section(text, READ_FIRST_HEADING)
    if first is None:
        probs.append(f"no '{READ_FIRST_HEADING}' section")
    if crit is None:
        return probs + [f"no '{CRITIC_HEADING}' section"]
    if CRITIC_DISCLAIMER not in crit:
        probs.append("Critic review lacks the sentence: " + CRITIC_DISCLAIMER)
    ids = critic_issue_ids(run)
    if ids is None:
        return probs + ["critic_review.md not found in the run folder"]
    answered: dict[str, str | None] = {}
    for line in crit.splitlines():
        if m := ISSUE_ROW.match(line.strip()):
            cells = [c.strip().strip("*_ ") for c in m.group(2).split("|")]
            answered[m.group(1)] = next((r for c in cells for r in CRITIC_RESPONSES
                                         if c.lower().startswith(r.lower())), None)
    if missing := [i for i in ids if i not in answered]:
        probs.append(f"critic issue(s) not answered in Critic review: {missing}")
    if extra := [i for i in answered if i not in ids]:
        probs.append(f"Critic review answers ID(s) not in critic_review.md: {extra}")
    if blank := [i for i, r in answered.items() if r is None]:
        probs.append(f"Critic review row(s) {blank} do not start a cell with one of {list(CRITIC_RESPONSES)}")
    outside = text
    for h in CRITIC_SECTIONS:
        if (sec := section(text, h)) is not None:
            outside = outside.replace(sec, "")
    for i in [i for i, r in answered.items() if r == "Still uncertain"]:
        if first is not None and not re.search(rf"\b{i}\b", first):
            probs.append(f"still-uncertain {i} is not named in '{READ_FIRST_HEADING}'")
        if not re.search(rf"\[Uncertain:\s*{i}\]", outside):
            probs.append(f"still-uncertain {i} has no [Uncertain: {i}] label next to a finding")
    return probs


MONEY_LINE = re.compile(r"revenue|at risk|at stake", re.IGNORECASE)
BIG_NUMBER = re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,])")


def money_problems(body: str, mapping: dict) -> list[str]:
    """Lines outside tables that give an amount of revenue without the currency label (M33). A table carries
    the label in its header; elsewhere every such line must say it."""
    code = (mapping.get("currency") or "").strip()
    probs = []
    for i, line in enumerate(body.splitlines(), start=1):
        s = line.strip()
        if not s or s.startswith("|") or s.startswith("#") or not MONEY_LINE.search(s):
            continue
        if (code and code in s) or "currency" in s.lower():
            continue
        # an amount counts as money only with money words right next to it ("16,721,230 at risk",
        # "revenue ... is 16,721,230"), so counts of bookings on the same line are not flagged
        for m in BIG_NUMBER.finditer(s):
            near = s[max(0, m.start() - 45):m.end() + 15]
            if MONEY_LINE.search(near):
                probs.append(f"line {i}: an amount of money without the currency label: {m.group(0)} in "
                             f"'{near.strip()}'")
                break
    return probs


def not_sure_problems(text: str, body: str) -> list[str]:
    """The analyst's own uncertainty must reach the box at the top (M36)."""
    first = section(text, READ_FIRST_HEADING) or ""
    rest = body
    for h in CRITIC_SECTIONS:
        if (sec := section(body, h)) is not None:
            rest = rest.replace(sec, "")
    n = len(re.findall(r"\bnot sure\b", rest, flags=re.IGNORECASE))
    if n and NOT_SURE_PREFIX not in first:
        return [f"the report says 'not sure' {n} time(s) but '{READ_FIRST_HEADING}' has no line starting "
                f"'{NOT_SURE_PREFIX}'"]
    return []


def sentences(text: str) -> list[tuple[int, str]]:
    out = []
    for i, line in enumerate(text.splitlines(), start=1):
        for s in re.split(r"(?<=[.!?;])\s+", line):
            out.append((i, s))
    return out


def report_check(run_dir) -> dict:
    run = run_paths(run_dir)["run"]
    report = run / "report.md"
    if not report.exists():
        raise SystemExit(f"STOP: {report} not found")
    text = report.read_text()
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    body = re.sub(r"`[^`]*`", "", body)          # file and column names in code spans
    body = re.sub(r"\]\([^)]*\)", "]", body)      # link targets

    allowed = allowed_numbers(run)
    allowed_critic = allowed | allowed_numbers(run, CRITIC_FILES)
    untraceable, current = [], ""
    for i, line in enumerate(body.splitlines(), start=1):
        if line.startswith("## "):
            current = line.strip()
        ok = allowed_critic if current in CRITIC_SECTIONS else allowed
        for m in NUM.finditer(line):
            dec = len(m.group(2)) if m.group(2) else 0
            val = float(m.group(1).replace(",", "") + (f".{m.group(2)}" if m.group(2) else ""))
            if (dec, round(val, dec)) not in ok:
                untraceable.append({"line": i, "number": m.group(0), "context": line.strip()[:120]})

    causal = []
    for i, s in sentences(body):
        for m in CAUSAL.finditer(s):
            if NEGATION.search(s) or ALLOWED_TECHNICAL.search(s):
                continue
            causal.append({"line": i, "phrase": m.group(0), "sentence": s.strip()[:160]})

    structure = []
    if BUSINESS_QUESTION not in text:
        structure.append("business question missing or not verbatim")
    lim = re.search(r"## Limits(.*?)(\n## |\Z)", text, flags=re.S)
    if not lim or "multiple comparisons" not in lim.group(1).lower():
        structure.append("Limits section missing or does not mention multiple comparisons")
    other = re.search(re.escape(OTHER_COLUMNS_HEADING) + r"(.*?)(\n## |\Z)", text, flags=re.S)
    if not other:
        structure.append(f"no '{OTHER_COLUMNS_HEADING}' section")
    elif (run / "mapping.json").exists():
        missing = [c for c in unused_columns(json.loads((run / "mapping.json").read_text()))
                   if f"`{c}`" not in other.group(1)]
        if missing:
            structure.append(f"'{OTHER_COLUMNS_HEADING}' does not list unused column(s): {missing}")
    if "<!-- ANALYST" in text:
        structure.append("an <!-- ANALYST --> placeholder is still in the report")
    mapping = json.loads((run / "mapping.json").read_text()) if (run / "mapping.json").exists() else {}
    structure += money_problems(body, mapping)
    structure += not_sure_problems(text, body)

    critic = critic_problems(run, text)
    result = {"numbers_checked": sum(1 for _ in NUM.finditer(body)), "untraceable_numbers": untraceable,
              "causal_phrases": causal, "structure_problems": structure, "critic_problems": critic,
              "passed": not (untraceable or causal or structure or critic)}
    write_json(run / "report_check.json", result)
    print(f"report_check {'PASSED' if result['passed'] else 'FAILED'}: {result['numbers_checked']} numbers, "
          f"{len(untraceable)} untraceable, {len(causal)} causal phrases, {len(structure)} structure problems, "
          f"{len(critic)} critic problems")
    for u in untraceable[:20]:
        print(f"  untraceable number {u['number']} (line {u['line']}): {u['context']}")
    for c in causal[:20]:
        print(f"  causal phrase '{c['phrase']}' (line {c['line']}): {c['sentence']}")
    for s in structure:
        print("  structure:", s)
    for s in critic:
        print("  critic:", s)
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: report_check.py <run_dir>")
    sys.exit(0 if report_check(sys.argv[1])["passed"] else 1)
