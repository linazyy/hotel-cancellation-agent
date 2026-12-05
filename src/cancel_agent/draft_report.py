"""Write report_draft.md: every table and number filled in from the run's files.

    .venv/bin/python src/cancel_agent/draft_report.py <run_dir>

Sections marked <!-- ANALYST: ... --> are for the analyst to write in plain English.
The analyst copies the draft to report.md, fills those sections, and must not
change any number in the tables. report_check.py fails while a marker is left.
"""
from __future__ import annotations

import json
import sys

import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import load_mapping, rel_path, run_paths, unused_columns  # noqa: E402
from contract import BUSINESS_QUESTION, CONFIG, money_label  # noqa: E402

OTHER_COLUMNS_HEADING = "## Other columns in your data"
OTHER_COLUMNS_TEXT = "not analysed; could be added to the contract after checking it is known at booking time"
READ_FIRST_HEADING = "## Read this first"
CRITIC_HEADING = "## Critic review"
CRITIC_DISCLAIMER = ("These responses were made by the analysing agent, not by a person. "
                     "Treat still-uncertain items as open questions.")
CRITIC_RESPONSES = ("Accepted and fixed", "Rejected", "Still uncertain")


def pct(x) -> str:
    return "n/a" if pd.isna(x) else f"{x * 100:.1f}%"


def pp(x) -> str:
    return "n/a" if pd.isna(x) else f"{x:+.1f} pp"


def money(x) -> str:
    return "n/a" if pd.isna(x) else f"{x:,.0f}"


def num(x) -> str:
    return "n/a" if pd.isna(x) else f"{int(x):,}"


def table(rows: list[list[str]], header: list[str]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def adjusted_cell(r) -> str:
    """The 'Adjusted check' table cell for one segment (r: its row of adjusted.csv, or None)."""
    if r is None or r.get("status") != "ok":
        return "not estimated" if r is None else "model failed"
    if str(r["holds_when_adjusted"]).startswith("not estimable"):
        return str(r["holds_when_adjusted"])          # no estimate shown: it must not be used (M16)
    return (f"{pp(r['ame_pp'])} [{r['ame_ci_low_pp']:+.1f}, {r['ame_ci_high_pp']:+.1f}]; "
            f"holds: {r['holds_when_adjusted']}")


def draft_report(run_dir) -> str:
    run = run_paths(run_dir)["run"]
    mapping = load_mapping(run)
    o = json.loads((run / "overall.json").read_text())
    od = json.loads((run / "overall_dedup.json").read_text())
    seg = pd.read_csv(run / "segments.csv")
    hyp = pd.read_csv(run / "hypotheses.csv", keep_default_na=False)
    adj = pd.read_csv(run / "adjusted.csv") if (run / "adjusted.csv").exists() else pd.DataFrame()
    dd = pd.read_csv(run / "dedup_comparison.csv")
    clog = json.loads((run / "clean_log.json").read_text())
    adj_by = {r["segment"]: r for _, r in adj.iterrows()} if len(adj) else {}
    dedup_verdict = {f"{r['characteristic']} = {r['level']}": str(r["verdict_dedup"]) for _, r in dd.iterrows()}
    hyp_d = pd.read_csv(run / "hypotheses_dedup.csv", keep_default_na=False)
    cur = money_label(mapping)                   # "EUR" if given, else "in the file's currency (assumed EUR)"
    rev_head = f"Revenue at risk ({cur})" if mapping.get("currency") else f"Revenue at risk, {cur}"

    def adj_text(label: str) -> str:
        return adjusted_cell(adj_by.get(label))

    L = [f"# Cancellation report: `{mapping['source_file']}`", ""]
    L += ["## Business question", "", f"**{BUSINESS_QUESTION}**", ""]
    L += [READ_FIRST_HEADING, "",
          "<!-- ANALYST (after the critic): one line with how many points the critic raised and how many were "
          "accepted and fixed, rejected, and still uncertain; then one line per still-uncertain point, starting "
          "with its ID (e.g. C3), saying what to check before acting. If report_check still fails after two "
          "corrections, say so here and list what failed. -->", ""]
    L += ["## Summary for the manager", "",
          "<!-- ANALYST: 5 plain-English bullets: overall rate, the top 3 high-risk segments by revenue "
          "at risk, the theory verdict, the deposit trap in one line, the first action to test. "
          "Use only numbers that appear in the tables below. -->", ""]

    # data used
    f = mapping["fields"]
    L += ["## Data used", "",
          f"Rows analysed: **{num(o['rows'])}** after the filters below. "
          f"Characteristics found: {', '.join(k for k in f if k != 'is_canceled')}. "
          f"Missing from this file: {', '.join(mapping.get('missing_fields', [])) or 'none'}.", ""]
    na = o.get("characteristics_not_analysable", {})
    if na:   # M17: found in the file but nothing to compare, so not segments and not counted as tested
        L += ["**Not analysable in this file** (not counted among the segments tested):", ""]
        L += [f"- `{c}`: {why}." for c, why in na.items()] + [""]
    L += [table([[k, f"`{v['column']}`" + (f" (cancelled = {v['positive_values']})"
                                           if k == "is_canceled" else "")] for k, v in f.items()],
                ["Standard field", "Your column"]), ""]
    excl = [[f"`{c}`", "leakage", r] for c, r in mapping.get("excluded_leakage", {}).items()]
    excl += [[f"`{c}`", "post-booking", r] for c, r in mapping.get("excluded_post_booking", {}).items()]
    excl += [[f"`{c}`", "personal data", "dropped before any value was read"] for c in mapping.get("dropped_pii", [])]
    if excl:
        L += ["Columns **not used**:", "", table(excl, ["Column", "Why", "Reason"]), ""]
    L += ["Row filters (each printed by `clean.py`):", "",
          table([[s["step"], num(s["rows_before"]), num(s["rows_after"]), num(s["removed"]), s["reason"]]
                 for s in clog["steps"]], ["Step", "Before", "After", "Removed", "Reason"]), ""]
    other = unused_columns(mapping)
    L += [OTHER_COLUMNS_HEADING, ""]
    L += ([f"- `{c}`: {OTHER_COLUMNS_TEXT}." for c in other] if other
          else ["None: every column was either analysed or excluded with a reason above."]) + [""]

    # overall
    L += ["## Overall cancellation rate", "",
          f"**{pct(o['overall_rate'])}** of bookings were cancelled ({num(o['cancellations'])} of "
          f"{num(o['rows'])}; 95% CI {pct(o['overall_ci_low'])} to {pct(o['overall_ci_high'])}). "
          f"Booked revenue on cancelled bookings (adr x nights, before any rebooking): "
          f"**{money(o['revenue_at_risk'])}** {cur}.", "",
          f"Decision rule: a segment is **high-risk** if its rate is at least {CONFIG['flag_threshold_pp']:.0f} pp "
          f"above the overall rate and its 95% CI lies above it; **low-risk** is the mirror image; segments "
          f"with fewer than {CONFIG['min_n']} bookings are **too small to judge**. "
          f"{o['segments_tested']} segments tested: {o['segments_high_risk']} high-risk, "
          f"{o['segments_low_risk']} low-risk, {o['segments_not_flagged']} not flagged, "
          f"{o['segments_too_small']} too small to judge.", ""]

    def seg_rows(df, ranked):
        rows = []
        for _, r in df.iterrows():
            label = f"{r['characteristic']} = {r['level']}"
            row = [label, num(r["n"]), pct(r["rate"]), f"{pct(r['ci_low'])} to {pct(r['ci_high'])}",
                   pp(r["diff_pp"]), money(r["revenue_at_risk"]), pct(r["duplicate_share"]), adj_text(label),
                   dedup_verdict.get(label, "n/a")]
            rows.append(([str(int(r["rank_revenue_at_risk"]))] if ranked else []) + row)
        return rows

    head = ["Segment", "Bookings", "Cancel rate", "95% CI", "vs overall", rev_head,
            "Duplicate rows", "Adjusted check (AME, 95% CI)", "Verdict without duplicates"]
    hr = seg[seg["verdict"] == "high-risk"].sort_values("rank_revenue_at_risk")
    lr = seg[seg["verdict"] == "low-risk"].sort_values("rate")
    ts = seg[seg["verdict"] == "too small to judge"]
    L += ["## High-risk segments, ranked by revenue at risk", ""]
    L += [table(seg_rows(hr, True), ["Rank"] + head) if len(hr) else "No segment is flagged high-risk.", ""]
    L += ["The adjusted check holds every other characteristic equal (logistic regression, HC1 errors); "
          "it is associational, not causal.", ""]
    L += ["<!-- ANALYST: 2-4 sentences on what the top segments have in common, in plain English. -->", ""]
    if (run / "fig_segments.png").exists():
        L += ["![Flagged segments](fig_segments.png)", ""]
    L += ["## Low-risk segments", ""]
    L += [table(seg_rows(lr, False), head) if len(lr) else "No segment is low-risk.", ""]
    L += ["## Too small to judge", "",
          (", ".join(f"{r['characteristic']} = {r['level']} (n = {num(r['n'])})" for _, r in ts.iterrows())
           or "None."), ""]

    # theory
    L += ["## Theory and hypotheses", "",
          "Theory, tested descriptively, not causally: bookings with more uncertainty about the stay are "
          "expected to cancel more often; bookings that show more commitment are expected to cancel less often. "
          "A hypothesis is supported only if every bin in its range gets the expected flag. The theory "
          "verdict uses H1 and H2 only: not supported if both fail; not falsified if neither fails and at "
          "least one is supported; otherwise inconclusive, including a mixed result (too small to judge "
          "does not count as failure). "
          "H3a and H3b are two signs of one idea (past behaviour, both from the customer's profile), "
          "not independent evidence.", ""]
    hrows = []
    for _, r in hyp.iterrows():
        hrows.append([r["id"], r["hypothesis"], r["expected"], str(r["bin"]),
                      # float first: with a not-testable row (empty n) the column is written as "389.0" (M24)
                      num(float(r["n"])) if r.get("n", "") != "" else "", pct(float(r["rate"])) if r.get("rate", "") != "" else "",
                      r["verdict"], f"**{r['result']}**"])
    L += [table(hrows, ["H", "Hypothesis", "Expected", "Bin", "Bookings", "Cancel rate", "Bin verdict", "Result"]), ""]
    L += [f"**Theory verdict: {o['theory_verdict']}.**", "",
          "<!-- ANALYST: 2-3 sentences interpreting the verdicts without causal language. -->", ""]

    # deposit trap
    if (run / "deposit_composition.csv").exists():
        dc = pd.read_csv(run / "deposit_composition.csv")
        cols = [c for c in ["deposit_type", "segment_level", "n", "cancel_rate", "median_lead_time_days", "top_market_segment", "top_market_segment_share", "top_distribution_channel",
                            "top_distribution_channel_share", "duplicate_share"] if c in dc]
        fmt = {"n": num, "cancel_rate": pct, "top_market_segment_share": pct,
               "top_distribution_channel_share": pct, "duplicate_share": pct,
               "median_lead_time_days": lambda x: "n/a" if pd.isna(x) else f"{x:.0f}"}
        L += ["## The deposit trap", "",
              table([[fmt.get(c, str)(r[c]) for c in cols] for _, r in dc.iterrows()], cols), "",
              "<!-- ANALYST: explain why the raw deposit gap is not evidence that deposits cause "
              "cancellations (who books each deposit type), and what a fair test would be. -->", ""]

    # dedup
    ch = dd[dd["verdict_changed"]]
    hres = lambda h: dict(zip(h["id"], h["result"]))  # noqa: E731
    hm, hd = hres(hyp), hres(hyp_d)
    L += ["## Robustness: main run and without duplicate rows, side by side", "",
          f"Of the {num(o['rows'])} rows analysed, {num(o['duplicate_rows'])} ({pct(o['duplicate_share'])}) "
          "are exact copies of an earlier row in the file. "
          "The file has no booking ID, so they may be separate rooms of one group booking (main run keeps them) "
          "or repeated records (the second column drops them).", ""]
    side = [["Rows analysed", num(o["rows"]), num(od["rows"])],
            ["Overall cancellation rate", pct(o["overall_rate"]), pct(od["overall_rate"])],
            ["Segments high-risk / low-risk / not flagged / too small",
             f"{o['segments_high_risk']} / {o['segments_low_risk']} / {o['segments_not_flagged']} / "
             f"{o['segments_too_small']}",
             f"{od['segments_high_risk']} / {od['segments_low_risk']} / {od['segments_not_flagged']} / "
             f"{od['segments_too_small']}"]]
    side += [[f"{h} result", hm.get(h, "n/a"), hd.get(h, "n/a")] for h in sorted(hm)]
    side += [["Theory verdict", o["theory_verdict"], od["theory_verdict"]]]
    L += [table(side, ["", "Main run (all rows)", "Without duplicates"]), ""]
    L += [f"{len(ch)} of {len(dd)} segment verdicts change without duplicates"
          + (":" if len(ch) else "."), ""]
    if len(ch):
        L += [table([[f"{r['characteristic']} = {r['level']}", str(r["verdict_main"]), str(r["verdict_dedup"]),
                      pct(r["rate_main"]), pct(r["rate_dedup"])] for _, r in ch.iterrows()],
                    ["Segment", "Verdict (all rows)", "Verdict (no duplicates)", "Rate (all)", "Rate (no dup.)"]), ""]
    L += ["<!-- ANALYST: say which conclusions DEPEND on keeping duplicates (any flag, hypothesis or theory "
          "verdict that changes above) and which hold either way; the summary and actions must rely mainly on "
          "the ones that hold either way. -->", ""]

    L += ["## What this report does not show", "",
          "<!-- ANALYST: plain English: these are links, not causes; name the main alternative explanation "
          "for the top flags (who books them). -->", ""]
    L += ["## Limits", "",
          "- **Associational, not causal.** Segments differ in many ways at once; the adjusted check holds "
          "the other recorded characteristics equal, not unrecorded ones.",
          f"- **Multiple comparisons.** {o['segments_tested']} segments are tested, so a few may pass the rule "
          "by chance; the 10 pp threshold and the CI condition reduce this but do not remove it. Flags are "
          "leads to test, not proof.",
          "- **Duplicates.** If duplicate rows are not separate bookings, sample sizes are overstated and the "
          "CIs too narrow (see the robustness section).",
          "- **Revenue at risk** is booked revenue on cancelled bookings; it ignores rooms that were resold.",
          "- **Excluded columns** (see Data used) may carry real information; they were left out to avoid "
          "using information recorded after the outcome.", ""]
    L += ["## Actions to test", "",
          "<!-- ANALYST: 2-3 actions, each tied to a flagged segment and framed as a test with a control group "
          "(e.g. an A/B test), with what to measure. -->", ""]
    L += [CRITIC_HEADING, "", CRITIC_DISCLAIMER, "",
          "The critic's full line-by-line audit and its own recomputation are in `critic_review.md` and "
          "`critic_recompute.py`, unedited.", "",
          "<!-- ANALYST: one table row per issue in the Issues table of critic_review.md: "
          "| ID | The critic's point | Where | Response | What it means for you |. "
          "Response starts with exactly one of: 'Accepted and fixed' (what changed; only if the flagged content "
          "itself changed, since a note next to unchanged content is 'Still uncertain'), 'Rejected' (the reason), "
          "'Still uncertain' (why). Every still-uncertain ID also goes in 'Read this first' and as "
          "[Uncertain: Cn] next to the finding it affects. If there are no issues, write 'The critic raised "
          "no issues.' -->", ""]
    L += ["## Checks passed", "",
          "<!-- ANALYST: validation.json, source_check.json, report_check.json results. -->", ""]
    L += ["## Assumptions", "", "See `assumptions.md` in this folder.", ""]
    text = "\n".join(L)
    (run / "report_draft.md").write_text(text)
    print(f"wrote {rel_path(run / 'report_draft.md')}")
    return text


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: draft_report.py <run_dir>")
    draft_report(sys.argv[1])
