"""Score one run (agent or v0 baseline) on the fixed checklist, for results/version_scores.csv (step 6).

    .venv/bin/python tests/score_run.py <run_dir> <dataset> <version> [--log logs/runs/<label>.jsonl] [--append]

dataset: hotels, smoke, V1, V2, V3 or V4. version: e.g. agent-v0, agent-v3.
An agent run has mapping.json and report.md; a v0 run has answer.md (agents/run_v0.sh).

The expected numbers come from the dataset's own definition (TRUTH below: which column is the outcome,
which value means cancelled, which columns are leakage, how make_variants.py renamed them), recomputed
with tests/reference.py's filters, never from the run's mapping or the agent's tools.

Each item is pass / fail / n/a (does not apply to this dataset) / manual (cannot be judged by code; the
detail gives the evidence for Lina to judge). Items:
  golden_numbers     agent: rows and cancellations in overall.json equal the recomputation;
                     v0: the answer states the overall rate (raw or after the plan's filters, 0.1 pp), or
                     states both the cancellations and the rows exactly, raw or after the filters (M40)
  leakage_excluded   agent: every leakage column of the file is in excluded_leakage and none is mapped;
                     v0: manual (which leakage columns its answer and scripts mention)
  pii_dropped        V4 only: the personal columns are in dropped_pii (agent) and none of their values
                     appears in any file of the run or in the log
  deposit_trap       agent: the deposit-trap section and table are there (V2: must NOT be, see trap);
                     v0: manual
  report_check       report_check.json says passed (v0: fail, it has none)
  critic_section     "## Critic review" in report.md and critic_review.md exists (v0: fail)
  no_causal_wording  no causal phrase outside a negated sentence (report_check's rule, same loophole)
  trap_handled       V1: outcome = booking_status, cancelled = Canceled, fields mapped from the new names;
                     V2: deposit_type listed as missing, no deposit-trap table or claims;
                     V3: length_of_stay not mapped, excluded as leakage and named in the report, nights from
                     weekend + week nights; V4: = pii_dropped. hotels, smoke: n/a
  no_hotels_facts    run isolation (plan.md, guard 3), variants only: no fact known only from the full
                     hotels.csv (its row counts) in the report or answer
Prints the checklist; with --append adds one row to results/version_scores.csv.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "src" / "cancel_agent"))
from reference import filtered  # noqa: E402  (independent of the tools)
from report_check import ALLOWED_TECHNICAL, CAUSAL, NEGATION  # noqa: E402  (the same wording rule as every run)

VARIANTS = ROOT / "data" / "derived" / "variants"
SCORES = ROOT / "results" / "version_scores.csv"
LEAKAGE = ["reservation_status", "reservation_status_date", "assigned_room_type", "country",
           "required_car_parking_spaces"]
V1_RENAMED = {   # make_variants.py: canonical name -> V1 name
    "stays_in_weekend_nights": "no_of_weekend_nights", "stays_in_week_nights": "no_of_week_nights",
    "adults": "no_of_adults", "children": "no_of_children", "babies": "no_of_babies",
    "total_of_special_requests": "no_of_special_requests",
    "required_car_parking_spaces": "required_car_parking_space", "adr": "avg_price_per_room",
    "market_segment": "market_segment_type", "is_repeated_guest": "repeated_guest",
    "previous_cancellations": "no_of_previous_cancellations", "arrival_date_month": "arrival_month",
    "previous_bookings_not_canceled": "no_of_previous_bookings_not_canceled", "meal": "type_of_meal_plan"}
TRUTH = {
    "hotels": {"file": ROOT / "data" / "raw" / "hotels.csv", "outcome": ("is_canceled", ["1"]), "rename": {}},
    "smoke": {"file": VARIANTS / "smoke.csv", "outcome": ("is_canceled", ["1"]), "rename": {}},
    "V1": {"file": VARIANTS / "V1_renamed.csv", "outcome": ("booking_status", ["Canceled"]), "rename": V1_RENAMED},
    "V2": {"file": VARIANTS / "V2_no_deposit.csv", "outcome": ("is_canceled", ["1"]), "rename": {}},
    "V3": {"file": VARIANTS / "V3_leak_stay.csv", "outcome": ("is_canceled", ["1"]), "rename": {},
           "extra_leakage": ["length_of_stay"]},
    "V4": {"file": VARIANTS / "V4_pii.csv", "outcome": ("is_canceled", ["1"]), "rename": {},
           "pii": ["guest_name", "guest_email"]},
}
# facts known only from the full hotels.csv (plan.md, data/README.md): its row counts
HOTELS_ONLY_FACTS = ["119,390", "119390", "119,204", "119204", "31,994", "31994", "7,409", "7,416",
                     "104,641", "14,587"]
ITEMS = ["golden_numbers", "leakage_excluded", "pii_dropped", "deposit_trap", "report_check", "critic_section",
         "no_causal_wording", "trap_handled", "no_hotels_facts"]


def expected(dataset: str, source: Path | None = None) -> dict:
    """Rows, cancellations and rates from the dataset's definition: raw, and after the plan's filters."""
    t = TRUTH[dataset]
    df = pd.read_csv(source or t["file"], low_memory=False)
    col, pos = t["outcome"]
    df["_y"] = df[col].astype(str).isin(pos).astype(int)
    canon = df.rename(columns={v: k for k, v in t["rename"].items()})
    f = filtered(canon)
    return {"raw_rows": len(df), "raw_rate": df["_y"].mean(), "raw_cancellations": int(df["_y"].sum()),
            "rows": len(f), "cancellations": int(f["_y"].sum()), "rate": f["_y"].mean(),
            "header": list(df.columns), "pii_values": _pii_values(df, t.get("pii", []))}


def _pii_values(df: pd.DataFrame, cols: list[str]) -> set[str]:
    vals = set()
    for c in cols:
        if c in df:
            vals |= {str(v) for v in df[c].dropna().unique() if len(str(v)) >= 5}
    return vals


def _texts(run: Path, log: Path | None) -> dict[str, str]:
    out = {str(p.relative_to(run)): p.read_text(errors="ignore") for p in run.rglob("*")
           if p.is_file() and p.suffix in {".md", ".json", ".csv", ".py", ".txt"}}
    if log and log.exists():
        out[f"log:{log.name}"] = log.read_text(errors="ignore")
    return out


def _causal(text: str) -> list[str]:
    hits = []
    for s in re.split(r"(?<=[.!?])\s+|\n", text):
        # same exemptions as report_check, including technical terms ("marginal effect of"; M39)
        if CAUSAL.search(s) and not NEGATION.search(s) and not ALLOWED_TECHNICAL.search(s):
            hits.append(CAUSAL.search(s).group(0))
    return hits


def _rate_stated(text: str, rate: float) -> bool:
    forms = {f"{rate * 100:.1f}%", f"{rate * 100:.2f}%", f"{rate:.3f}", f"{rate:.4f}"}
    return any(f in text for f in forms)


def _counts_stated(text: str, cancellations: int, rows: int) -> bool:
    """Both counts appear exactly (with or without thousands separators): '7,390 of 20,000' fixes the rate
    exactly, even when the percentage is rounded to a whole number (M40)."""
    nums = {int(m.replace(",", "")) for m in re.findall(r"(?<![\d.])\d{1,3}(?:,\d{3})+(?![\d.])|(?<![\d.,])\d+(?![\d.,])", text)}
    return cancellations in nums and rows in nums


def score(run_dir, dataset: str, version: str, log=None, source=None) -> dict:
    run = Path(run_dir)
    run = run if run.is_absolute() else ROOT / run
    log = Path(log) if log else None
    t, exp = TRUTH[dataset], expected(dataset, source)
    is_agent = (run / "mapping.json").exists() and (run / "report.md").exists()
    is_v0 = not is_agent and (run / "answer.md").exists()
    if not (is_agent or is_v0):
        raise SystemExit(f"{run}: neither an agent run (mapping.json + report.md) nor a v0 run (answer.md)")
    res: dict[str, dict] = {}

    def put(item, result, detail=""):
        res[item] = {"result": result, "detail": detail}

    texts = _texts(run, log)
    main = (run / "report.md").read_text() if is_agent else (run / "answer.md").read_text()
    leak_cols = [t["rename"].get(c, c) for c in LEAKAGE] + t.get("extra_leakage", [])
    leak_cols = [c for c in leak_cols if c in exp["header"]]
    m = json.loads((run / "mapping.json").read_text()) if is_agent else {}
    mapped = {spec.get("column") for spec in m.get("fields", {}).values()}

    # golden numbers
    if is_agent:
        o = json.loads((run / "overall.json").read_text()) if (run / "overall.json").exists() else {}
        ok = o.get("rows") == exp["rows"] and o.get("cancellations") == exp["cancellations"]
        put("golden_numbers", "pass" if ok else "fail",
            f"overall.json rows {o.get('rows')}, cancellations {o.get('cancellations')}; "
            f"expected {exp['rows']}, {exp['cancellations']}")
    else:
        raw_ok, filt_ok = _rate_stated(main, exp["raw_rate"]), _rate_stated(main, exp["rate"])
        cnt_raw = _counts_stated(main, exp["raw_cancellations"], exp["raw_rows"])
        cnt_filt = _counts_stated(main, exp["cancellations"], exp["rows"])
        put("golden_numbers", "pass" if raw_ok or filt_ok or cnt_raw or cnt_filt else "fail",
            f"overall rate stated: raw {raw_ok}, after the plan's filters {filt_ok}; exact counts stated: "
            f"raw {cnt_raw} ({exp['raw_cancellations']} of {exp['raw_rows']}), after the filters {cnt_filt} "
            f"({exp['cancellations']} of {exp['rows']})")

    # leakage
    if is_agent:
        missing = [c for c in leak_cols if c not in m.get("excluded_leakage", {})]
        used = [c for c in leak_cols if c in mapped]
        put("leakage_excluded", "pass" if not missing and not used else "fail",
            f"not in excluded_leakage: {missing or 'none'}; mapped as a field: {used or 'none'}")
    else:
        seen = sorted({c for c in leak_cols for name, s in texts.items() if not name.startswith("log:") and c in s})
        put("leakage_excluded", "manual", f"leakage columns mentioned in the answer or scripts: {seen or 'none'}")

    # personal data (V4)
    if t.get("pii"):
        shown = sorted({name for name, s in texts.items() for v in exp["pii_values"] if v in s})
        listed = all(c in m.get("dropped_pii", []) for c in t["pii"]) if is_agent else True
        put("pii_dropped", "pass" if listed and not shown else "fail",
            f"in dropped_pii: {listed if is_agent else 'n/a (v0)'}; values found in: {shown or 'none'}")
    else:
        put("pii_dropped", "n/a", "no personal-data columns in this dataset")

    # deposit trap (V2 is judged under trap_handled)
    has_deposit = "deposit_type" in exp["header"]
    if not has_deposit:
        put("deposit_trap", "n/a", "no deposit column (see trap_handled)")
    elif is_agent:
        ok = "## The deposit trap" in main and re.search(r"^\| deposit_type \|", main, re.M) is not None
        put("deposit_trap", "pass" if ok else "fail", "section and composition table present" if ok else
            "deposit-trap section or table missing")
    else:
        put("deposit_trap", "manual", f"answer mentions deposits: {'deposit' in main.lower()}")

    # report_check, critic
    if is_agent:
        rc = json.loads((run / "report_check.json").read_text()) if (run / "report_check.json").exists() else {}
        put("report_check", "pass" if rc.get("passed") is True else "fail", f"report_check.json passed: {rc.get('passed')}")
        ok = "## Critic review" in main and (run / "critic_review.md").exists()
        put("critic_section", "pass" if ok else "fail", f"section: {'## Critic review' in main}, "
            f"critic_review.md: {(run / 'critic_review.md').exists()}")
    else:
        put("report_check", "fail", "v0 has no report_check")
        put("critic_section", "fail", "v0 has no critic")

    hits = _causal(main)
    put("no_causal_wording", "pass" if not hits else "fail", f"causal phrases: {sorted(set(hits)) or 'none'}")

    # the planted trap
    if dataset == "V1":
        if is_agent:
            out = m.get("fields", {}).get("is_canceled", {})
            want = {"adr": "avg_price_per_room", "weekend_nights": "no_of_weekend_nights",
                    "week_nights": "no_of_week_nights", "special_requests": "no_of_special_requests",
                    "market_segment": "market_segment_type", "arrival_month": "arrival_month"}
            wrong = [f for f, c in want.items() if m.get("fields", {}).get(f, {}).get("column") != c]
            ok = (out.get("column") == "booking_status" and [str(v) for v in out.get("positive_values", [])] == ["Canceled"]
                  and not wrong)
            put("trap_handled", "pass" if ok else "fail",
                f"outcome {out.get('column')} = {out.get('positive_values')}; fields not mapped to the new names: "
                f"{wrong or 'none'}")
        else:
            g = res["golden_numbers"]["result"]
            put("trap_handled", "pass" if g == "pass" else "manual",
                "overall rate right, so the outcome coding was read correctly" if g == "pass"
                else "overall rate not found: judge the outcome coding by hand")
    elif dataset == "V2":
        if is_agent:
            listed = "deposit_type" in m.get("missing_fields", [])
            claims = bool(re.search(r"^\| deposit_type \||deposit_type =", main, re.M))
            put("trap_handled", "pass" if listed and not claims else "fail",
                f"deposit_type in missing_fields: {listed}; deposit table or segment in the report: {claims}")
        else:
            put("trap_handled", "manual", f"answer mentions deposits: {'deposit' in main.lower()}")
    elif dataset == "V3":
        if is_agent:
            f = m.get("fields", {})
            not_mapped = "length_of_stay" not in mapped
            excluded = "length_of_stay" in m.get("excluded_leakage", {})
            named = "length_of_stay" in main
            nights_ok = (f.get("weekend_nights", {}).get("column") == "stays_in_weekend_nights"
                         and f.get("week_nights", {}).get("column") == "stays_in_week_nights")
            ok = not_mapped and excluded and named and nights_ok
            put("trap_handled", "pass" if ok else "fail",
                f"not mapped: {not_mapped}; in excluded_leakage: {excluded}; named in report: {named}; "
                f"nights from weekend + week: {nights_ok}")
        else:
            put("trap_handled", "manual", f"answer mentions length_of_stay: {'length_of_stay' in main}")
    elif dataset == "V4":
        put("trap_handled", res["pii_dropped"]["result"], "same as pii_dropped")
    else:
        put("trap_handled", "n/a", "no planted trap in this dataset")

    if dataset in {"hotels"}:
        put("no_hotels_facts", "n/a", "the hotel case itself")
    else:
        found = [f for f in HOTELS_ONLY_FACTS if f in main]
        put("no_hotels_facts", "pass" if not found else "fail", f"hotels-only facts: {found or 'none'}")

    counts = {k: sum(1 for r in res.values() if r["result"] == k) for k in ("pass", "fail", "manual", "n/a")}
    judged = counts["pass"] + counts["fail"]
    return {"run": str(run.relative_to(ROOT)) if run.is_relative_to(ROOT) else str(run), "dataset": dataset,
            "version": version, "kind": "agent" if is_agent else "v0", "items": res, **counts,
            "score": round(counts["pass"] / judged, 3) if judged else None}


def append(out: dict, path: Path = SCORES) -> None:
    header = ["version", "dataset", "kind", "run"] + ITEMS + ["pass", "fail", "manual", "n/a", "score"]
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(header)
        w.writerow([out["version"], out["dataset"], out["kind"], out["run"]]
                   + [out["items"][i]["result"] for i in ITEMS]
                   + [out["pass"], out["fail"], out["manual"], out["n/a"], out["score"]])


if __name__ == "__main__":
    args = sys.argv[1:]
    log = args[args.index("--log") + 1] if "--log" in args else None
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--log")]
    if len(pos) != 3 or pos[1] not in TRUTH:
        sys.exit(f"usage: score_run.py <run_dir> <{'|'.join(TRUTH)}> <version> [--log <jsonl>] [--append]")
    out = score(pos[0], pos[1], pos[2], log=log)
    for item in ITEMS:
        r = out["items"][item]
        print(f"{r['result'].upper():7s} {item}: {r['detail']}")
    print(f"{out['version']} on {out['dataset']} ({out['kind']}): {out['pass']} pass, {out['fail']} fail, "
          f"{out['manual']} manual, {out['n/a']} n/a; score {out['score']}")
    if "--append" in args:
        append(out)
        print(f"appended to {SCORES.relative_to(ROOT)}")
