"""Run every numeric step in order, then write the report draft.

    .venv/bin/python src/cancel_agent/pipeline.py <run_dir>

validate -> clean -> segments -> adjusted check -> clean --dedup -> segments --dedup
-> compare flags -> report draft -> check the source file is unchanged.
Stops at the first failing step.
"""
from __future__ import annotations

import sys

import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from clean import clean  # noqa: E402
from common import load_mapping, rel_path, run_paths, sha256, source_path, write_json  # noqa: E402
from contract import CONFIG  # noqa: E402
from draft_report import draft_report  # noqa: E402
from model import model  # noqa: E402
from segments import segments  # noqa: E402
from validate import validate  # noqa: E402


def compare_dedup(run) -> pd.DataFrame:
    a = pd.read_csv(run / "segments.csv")
    b = pd.read_csv(run / "segments_dedup.csv")
    m = a.merge(b, on=["characteristic", "level"], how="outer", suffixes=("_main", "_dedup"))
    m["verdict_changed"] = m["verdict_main"] != m["verdict_dedup"]
    cols = ["characteristic", "level", "n_main", "rate_main", "verdict_main", "n_dedup",
            "rate_dedup", "verdict_dedup", "verdict_changed"]
    out = m[cols].sort_values(["verdict_changed", "characteristic"], ascending=[False, True])
    out.to_csv(run / "dedup_comparison.csv", index=False)
    print(f"[dedup] {int(m['verdict_changed'].sum())} of {len(m)} segment verdicts change without duplicates")
    return out


def pipeline(run_dir) -> None:
    paths = run_paths(run_dir)
    run = paths["run"]
    write_json(run / "config.json", CONFIG)
    print("== 1/7 validate"); v = validate(run_dir)
    if not v["passed"]:
        sys.exit("STOP: validation failed; fix mapping.json (see validation.json)")
    print("== 2/7 clean"); clean(run_dir)
    print("== 3/7 segments"); segments(run_dir)
    print("== 4/7 adjusted check"); model(run_dir)
    print("== 5/7 dedup robustness"); clean(run_dir, dedup=True); segments(run_dir, dedup=True)
    compare_dedup(run)
    print("== 6/7 report draft"); draft_report(run_dir)
    print("== 7/7 source file unchanged?")
    src = source_path(load_mapping(run))
    same = sha256(src) == v["source_sha256"]
    write_json(run / "source_check.json", {"source_file": rel_path(src), "sha256_before": v["source_sha256"],
                                            "unchanged": same})
    if not same:
        sys.exit(f"STOP: {rel_path(src)} changed during the run")
    print(f"source file unchanged (sha256 {v['source_sha256'][:12]}...). Pipeline done: {rel_path(run)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: pipeline.py <run_dir>")
    pipeline(sys.argv[1])
