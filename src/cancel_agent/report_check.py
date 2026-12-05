"""Check a finished report against its run's files.

    .venv/bin/python src/cancel_agent/report_check.py <run_dir>

Fails (exit 1) if:
  1. a number in report.md does not appear (allowing for rounding and %) in a file
     the pipeline wrote in <run_dir>;
  2. causal phrasing is used, other than in a negated sentence ("does not cause");
  3. a required part is missing: the business question verbatim, a Critic review
     with Flagged / Fixed / Still uncertain, Limits mentioning multiple comparisons,
     "Other columns in your data" naming every column that was neither used nor excluded;
  4. an <!-- ANALYST --> placeholder is left.
Writes <run_dir>/report_check.json.
"""
from __future__ import annotations

import json
import re
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import run_paths, unused_columns, write_json  # noqa: E402
from contract import BUSINESS_QUESTION  # noqa: E402
from draft_report import OTHER_COLUMNS_HEADING  # noqa: E402

# files written by the pipeline (not by the language model) are the only trusted sources
PIPELINE_FILES = ["overall.json", "overall_dedup.json", "segments.csv", "segments_dedup.csv",
                  "hypotheses.csv", "hypotheses_dedup.csv", "adjusted.csv", "dedup_comparison.csv",
                  "deposit_composition.csv", "clean_log.json", "clean_log_dedup.json",
                  "validation.json", "source_check.json", "config.json", "mapping.json"]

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


def allowed_numbers(run) -> set[tuple[int, float]]:
    """(decimals, value) pairs that a report may quote, from every pipeline file."""
    vals: list[float] = []
    for name in PIPELINE_FILES:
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
    untraceable = []
    for i, line in enumerate(body.splitlines(), start=1):
        for m in NUM.finditer(line):
            dec = len(m.group(2)) if m.group(2) else 0
            val = float(m.group(1).replace(",", "") + (f".{m.group(2)}" if m.group(2) else ""))
            if (dec, round(val, dec)) not in allowed:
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
    crit = re.search(r"## Critic review(.*?)(\n## |\Z)", text, flags=re.S)
    if not crit:
        structure.append("no '## Critic review' section")
    else:
        for word in ("Flagged", "Fixed", "Still uncertain"):
            if word.lower() not in crit.group(1).lower():
                structure.append(f"Critic review has no '{word}' part")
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

    result = {"numbers_checked": sum(1 for _ in NUM.finditer(body)), "untraceable_numbers": untraceable,
              "causal_phrases": causal, "structure_problems": structure,
              "passed": not (untraceable or causal or structure)}
    write_json(run / "report_check.json", result)
    print(f"report_check {'PASSED' if result['passed'] else 'FAILED'}: {result['numbers_checked']} numbers, "
          f"{len(untraceable)} untraceable, {len(causal)} causal phrases, {len(structure)} structure problems")
    for u in untraceable[:20]:
        print(f"  untraceable number {u['number']} (line {u['line']}): {u['context']}")
    for c in causal[:20]:
        print(f"  causal phrase '{c['phrase']}' (line {c['line']}): {c['sentence']}")
    for s in structure:
        print("  structure:", s)
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: report_check.py <run_dir>")
    sys.exit(0 if report_check(sys.argv[1])["passed"] else 1)
