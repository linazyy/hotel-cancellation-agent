"""Adds Lina's verdicts on the scorer's manual items to the version scores.

Usage: .venv/bin/python tests/apply_judgments.py
Reads results/version_scores.csv (tests/score_run.py) and results/v0_manual_judgments.csv (Lina),
writes results/version_scores_judged.csv and prints it. version_scores.csv is not changed.

Rule (plan.md, analysis choice 17): pass = 1, fail = 0, partly = 0.5.
score_with_judgments = (pass + judged pass + 0.5 x partly) / (pass + fail + judged items).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALUE = {"pass": 1.0, "partly": 0.5, "fail": 0.0}


def main():
    judgments = {}
    with (ROOT / "results" / "v0_manual_judgments.csv").open() as f:
        for r in csv.DictReader(f):
            verdict = r["lina_verdict"].strip().lower()
            assert verdict in VALUE, f"{r['dataset']} {r['item']}: unknown verdict {verdict!r}"
            judgments[(r["dataset"], r["item"])] = verdict

    rows, used = [], set()
    with (ROOT / "results" / "version_scores.csv").open() as f:
        for r in csv.DictReader(f):
            manual = [k for k, v in r.items() if v == "manual"]
            judged = []
            for item in manual:
                key = (r["dataset"], item)
                assert r["kind"] == "v0" and key in judgments, f"no verdict for {r['version']} {key}"
                judged.append(judgments[key])
                used.add(key)
            n_pass, n_fail = int(r["pass"]), int(r["fail"])
            points = n_pass + sum(VALUE[v] for v in judged)
            total = n_pass + n_fail + len(judged)
            rows.append({
                "version": r["version"], "dataset": r["dataset"], "run": r["run"],
                "auto_pass": n_pass, "auto_fail": n_fail, "auto_score": r["score"],
                "judged_pass": judged.count("pass"), "judged_partly": judged.count("partly"),
                "judged_fail": judged.count("fail"),
                "score_with_judgments": round(points / total, 3) if total else "",
            })
    assert used == set(judgments), f"verdicts not matched to a manual item: {set(judgments) - used}"

    out = ROOT / "results" / "version_scores_judged.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['version']:9} {r['dataset']:7} auto {r['auto_score']:6} -> with judgments "
              f"{r['score_with_judgments']}  (+{r['judged_pass']} pass, {r['judged_partly']} partly, "
              f"{r['judged_fail']} fail)")
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
