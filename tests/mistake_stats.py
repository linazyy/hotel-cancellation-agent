"""Counts for mistakes.md section 3, from the mistake log in mistakes.md section 2.

Usage: .venv/bin/python tests/mistake_stats.py
Writes results/mistake_counts.csv (dimension, value, n, ids) and prints it.

- type:   the first error type in the log's Type column (primary); secondary types are counted
          separately as dimension "type_secondary".
- phase:  parsed from the "Where" column (Run A / Traps / Smoke / Step 4-6 evaluation / Development).
- finder: hand-coded from the "How found" column (FINDER below), one primary finder per mistake.
- impact: hand-coded from the "Impact on numbers" column (IMPACT below).
The hand codes are a reading of the log, made by Claude and listed here so they can be checked.
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Primary finder, from the "How found" column.
FINDER = {
    "Lina": ["M2", "M4", "M7", "M9", "M10", "M12", "M13", "M29", "M35", "M36", "M37", "M42"],
    "Claude (self-review, while building or checking)": ["M1", "M3", "M14", "M15", "M18", "M19", "M20",
                                                         "M25", "M28", "M39", "M40", "M41"],
    "automated tests (pytest)": ["M5", "M6", "M11", "M23", "M24"],
    "the agent's own critic (in the run)": ["M16", "M17", "M21", "M22", "M26", "M27", "M30", "M31",
                                            "M32", "M33", "M43"],
    "critic in a separate session": ["M34", "M38"],
    "external review (verified by Lina)": ["M8"],
}

# Impact, from the "Impact on numbers" column.
IMPACT = {
    "found before any analysis ran": ["M1", "M2", "M3", "M4", "M7", "M8", "M9", "M10", "M11", "M12",
                                      "M13", "M14", "M15"],
    "a number, count or verdict was wrong or missing": ["M5", "M6", "M16", "M17", "M21", "M35"],
    "numbers right; explanation, wording or label wrong": ["M18", "M22", "M26", "M27", "M30", "M31",
                                                           "M32", "M33", "M34", "M36", "M37", "M38", "M42", "M43"],
    "pipeline would stop or the trail was incomplete": ["M19", "M20", "M23", "M24", "M28", "M29"],
    "evidence shown for a judgment was wrong": ["M41"],
    "personal details in results files": ["M25"],
    "scores only": ["M39", "M40"],
}


def log_rows():
    text = (ROOT / "mistakes.md").read_text()
    text = text.split("## 2. The mistake log", 1)[1].split("## 3.", 1)[0]  # the log only, not section 1's tables
    rows = []
    for line in text.splitlines():
        m = re.match(r"\| (M\d+) \|", line)
        if m:
            cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
            rows.append({"id": cells[0], "where": cells[2], "type": cells[3]})
    return rows


def phase(where):
    if where.startswith("Run A"):
        return "run A (hotels case)"
    if where.startswith("Traps"):
        return "reuse traps V1–V4"
    if "smoke" in where.split(",")[0].lower():
        return "smoke tests"
    if where.startswith("Step"):
        return "evaluation (v0 runner, scorer, judging)"
    return "development (no run)"


def main():
    rows = log_rows()
    ids = [r["id"] for r in rows]
    for name, codes in (("finder", FINDER), ("impact", IMPACT)):
        coded = [i for v in codes.values() for i in v]
        assert sorted(coded) == sorted(ids), f"{name}: coded {sorted(set(coded) ^ set(ids))} differ from the log"
    print(f"mistakes in the log: {len(rows)}")

    groups = defaultdict(list)
    for r in rows:
        types = re.findall(r"E\d", r["type"])
        groups[("type", types[0])].append(r["id"])
        for t in types[1:]:
            groups[("type_secondary", t)].append(r["id"])
        groups[("phase", phase(r["where"]))].append(r["id"])
    for dim, codes in (("finder", FINDER), ("impact", IMPACT)):
        for value, members in codes.items():
            groups[(dim, value)] = [i for i in ids if i in members]
    for t in ["E1", "E2", "E3", "E4", "E5", "E6", "E7"]:
        groups.setdefault(("type", t), [])

    out = ROOT / "results" / "mistake_counts.csv"
    order = {"type": 0, "type_secondary": 1, "phase": 2, "finder": 3, "impact": 4}
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dimension", "value", "n", "ids"])
        for (dim, value), members in sorted(groups.items(), key=lambda kv: (order[kv[0][0]], kv[0][1])):
            w.writerow([dim, value, len(members), " ".join(members)])
            print(f"{dim:15} {value:52} {len(members):3}  {' '.join(members)}")
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
