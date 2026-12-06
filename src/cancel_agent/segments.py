"""Cancellation rate, Wilson CI, revenue at risk and verdict for every segment.

    .venv/bin/python src/cancel_agent/segments.py <run_dir> [--dedup]

Writes to <run_dir>:
  overall[_dedup].json        overall rate, CI, revenue at risk, theory verdict
  segments[_dedup].csv        one row per characteristic level, with its verdict
  hypotheses[_dedup].csv      H1, H2, H3a, H3b tested with the same decision rule
  deposit_composition.csv     who books each deposit type (main run only)
  fig_segments.png            flagged and low-risk segments with CIs (main run only)
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import run_paths, wilson, write_json  # noqa: E402
from contract import BUSINESS_QUESTION, CONFIG, SEGMENT_FEATURES  # noqa: E402

HYPOTHESES = [
    # id, theory part, description, segment feature, bins in its range, expected verdict
    ("H1", "uncertainty", "lead time 181-365 and >365 days", "lead_time_bin", ["181-365", ">365"],
     "high-risk"),
    ("H2", "commitment", "1 and 2+ special requests", "special_requests_bin", ["1", "2+"], "low-risk"),
    # H3a and H3b: two signs of one idea (past behaviour), not independent evidence (plan.md)
    ("H3a", "past behaviour", "1 and 2+ previous cancellations",
     "previous_cancellations_bin", ["1", "2+"], "high-risk"),
    ("H3b", "past behaviour", "1 and 2+ previous bookings not cancelled",
     "previous_bookings_not_canceled_bin", ["1", "2+"], "low-risk"),
]
OPPOSITE = {"high-risk": "low-risk", "low-risk": "high-risk"}
FAIL = {"not supported", "contradicted"}


def hypothesis_result(verdicts: list[str], expected: str) -> str:
    """plan.md: supported only if every bin in the range gets the expected flag."""
    if any(v == OPPOSITE[expected] for v in verdicts):
        return "contradicted"
    if all(v == expected for v in verdicts):
        return "supported"
    if all(v in (expected, "too small to judge") for v in verdicts):
        return "too small to judge"
    return "not supported"


def theory_verdict(h1: str, h2: str) -> str:
    """plan.md, 'What would prove the theory wrong' (all 25 combinations are tested):
    not supported  - H1 and H2 both fail (not supported / contradicted);
    not falsified  - neither fails and at least one is supported;
    inconclusive   - everything else: a mixed result (one supported, one fails), one fails and the other
                     cannot be judged, or neither can be judged. Too small / not testable is not failure."""
    if h1 in FAIL and h2 in FAIL:
        return "not supported (H1 and H2 both fail)"
    if h1 not in FAIL and h2 not in FAIL and "supported" in (h1, h2):
        return "not falsified (neither H1 nor H2 fails, and at least one is supported)"
    if (h1 == "supported" and h2 in FAIL) or (h2 == "supported" and h1 in FAIL):
        return "inconclusive (mixed: one of H1, H2 is supported and the other fails)"
    return "inconclusive (H1 and H2 cannot both be judged)"


def verdict(n: int, rate: float, lo: float, hi: float, overall: float) -> str:
    """The decision rule from plan.md (thresholds in contract.CONFIG)."""
    if n < CONFIG["min_n"]:
        return "too small to judge"
    # compare in pp with a tiny tolerance so that exactly +/-10 pp counts (plan: "at least" / "at most");
    # without it 0.3 - 0.1 = 0.19999999999999998 and a -10.0 pp segment was missed (see M6)
    diff_pp, t, eps = (rate - overall) * 100, CONFIG["flag_threshold_pp"], 1e-9
    if diff_pp >= t - eps and lo > overall:
        return "high-risk"
    if diff_pp <= -t + eps and hi < overall:
        return "low-risk"
    return "not flagged"


def revenue_at_risk(df: pd.DataFrame) -> float:
    if "adr" not in df or "nights" not in df:
        return float("nan")
    c = df[df["is_canceled"] == 1]
    return float((c["adr"] * c["nights"]).sum())


def describe(group: pd.DataFrame, overall: float) -> dict:
    n, k = len(group), int(group["is_canceled"].sum())
    rate = k / n if n else float("nan")
    lo, hi = wilson(k, n, CONFIG["ci_level"])
    return {"n": n, "cancellations": k, "rate": rate, "ci_low": lo, "ci_high": hi,
            "diff_pp": (rate - overall) * 100, "revenue_at_risk": revenue_at_risk(group),
            "duplicate_share": float(group["is_dup"].mean()) if "is_dup" in group else float("nan"),
            "verdict": verdict(n, rate, lo, hi, overall)}


def segments(run_dir, dedup: bool = False) -> pd.DataFrame:
    paths = run_paths(run_dir)
    suffix = "_dedup" if dedup else ""
    df = pd.read_csv(paths["derived"] / f"clean{suffix}.csv", low_memory=False)
    n, k = len(df), int(df["is_canceled"].sum())
    overall = k / n
    lo, hi = wilson(k, n, CONFIG["ci_level"])

    rows, not_analysable = [], {}
    for feat in SEGMENT_FEATURES:
        if feat not in df:
            continue
        levels = df[feat].astype(str).unique()
        if len(levels) < 2:
            # one level = the whole file: nothing to compare, so it is not a segment and not counted (M17)
            not_analysable[feat] = (
                f"every level had fewer than {CONFIG['rare_level_min_n']} bookings, so all were pooled into "
                f"one level ('Other') that is the whole file" if levels[0] == "Other"
                else f"only one level in this file ('{levels[0]}')")
            print(f"[not analysable] {feat}: {not_analysable[feat]}")
            continue
        for level, g in df.groupby(df[feat].astype(str), sort=True):
            rows.append({"characteristic": feat, "level": level, **describe(g, overall)})
    seg = pd.DataFrame(rows)
    order = {"high-risk": 0, "low-risk": 1, "not flagged": 2, "too small to judge": 3}
    seg = seg.sort_values(by=["verdict", "revenue_at_risk"],
                          key=lambda s: s.map(order) if s.name == "verdict" else -s.fillna(0))
    seg["rank_revenue_at_risk"] = np.nan
    hr = seg["verdict"] == "high-risk"
    seg.loc[hr, "rank_revenue_at_risk"] = range(1, int(hr.sum()) + 1)
    seg.to_csv(paths["run"] / f"segments{suffix}.csv", index=False)

    hyp, res = [], {}
    for hid, part, desc, feat, bins, expected in HYPOTHESES:
        if feat not in df:
            res[hid] = "not testable"
            hyp.append({"id": hid, "theory_part": part, "hypothesis": desc, "expected": expected,
                        "bin": "", "verdict": "column missing", "result": "not testable"})
            continue
        verdicts, rows_h = [], []
        for b in bins:
            g = df[df[feat].astype(str) == b]
            d = describe(g, overall) if len(g) else {"n": 0, "verdict": "too small to judge"}
            verdicts.append(d["verdict"])
            rows_h.append({"id": hid, "theory_part": part, "hypothesis": desc, "expected": expected,
                           "bin": b, **d})
        res[hid] = hypothesis_result(verdicts, expected)
        hyp += [{**r, "result": res[hid]} for r in rows_h]
    hyp = pd.DataFrame(hyp)
    hyp.to_csv(paths["run"] / f"hypotheses{suffix}.csv", index=False)
    theory = theory_verdict(res.get("H1", "not testable"), res.get("H2", "not testable"))

    summary = {
        "business_question": BUSINESS_QUESTION,
        "rows": n, "cancellations": k, "overall_rate": overall, "overall_ci_low": lo,
        "overall_ci_high": hi, "revenue_at_risk": revenue_at_risk(df),
        "duplicate_rows": int(df["is_dup"].sum()) if "is_dup" in df else None,
        "duplicate_share": float(df["is_dup"].mean()) if "is_dup" in df else None,
        # M32: the same count on the analysed columns only, as a sensitivity check (from clean_log.json)
        "duplicate_rows_on_analysed_columns": _dup_analysed(paths["run"]) if not dedup else None,
        "segments_tested": int(len(seg)),
        "segments_high_risk": int((seg["verdict"] == "high-risk").sum()),
        "segments_low_risk": int((seg["verdict"] == "low-risk").sum()),
        # judged (n >= min_n) but neither flag: printed too, so the four counts add up to segments_tested (M21)
        "segments_not_flagged": int((seg["verdict"] == "not flagged").sum()),
        "segments_too_small": int((seg["verdict"] == "too small to judge").sum()),
        "characteristics_not_analysable": not_analysable,
        "hypotheses": res, "theory_verdict": theory, "config": CONFIG,
    }
    write_json(paths["run"] / f"overall{suffix}.json", summary)
    print(f"overall rate {overall:.3f} [{lo:.3f}, {hi:.3f}] on {n:,} rows; "
          f"{summary['segments_high_risk']} high-risk, {summary['segments_low_risk']} low-risk, "
          f"{summary['segments_not_flagged']} not flagged, "
          f"{summary['segments_too_small']} too small, of {len(seg)} segments")
    print("hypotheses:", res, "| theory:", theory)

    if not dedup:
        _deposit_composition(df, paths["run"])
        _flag_composition(df, seg, paths["run"])
        _figure(seg, overall, paths["run"])
    return seg


def _dup_analysed(run):
    log = run / "clean_log.json"
    if not log.exists():
        return None
    return __import__("json").loads(log.read_text()).get("duplicate_rows_on_analysed_columns")


COMPOSITION_FEATURES = ("market_segment", "distribution_channel", "customer_type", "deposit_type")


def _flag_composition(df: pd.DataFrame, seg: pd.DataFrame, run) -> None:
    """Who books each flagged segment, and how far the high-risk segments overlap (M30), so that any
    explanation of a flag can cite a run file instead of a guess.

    flag_composition.csv: per high-risk or low-risk segment, its most common market segment, channel,
        customer type and deposit type (with shares) and median lead time.
    flag_overlap.csv: per ordered pair of high-risk segments (A, B), the share of A's bookings that are
        also in B.
    """
    flagged = seg[seg["verdict"].isin(["high-risk", "low-risk"])]
    masks, comp = {}, []
    for _, s in flagged.iterrows():
        label = f"{s['characteristic']} = {s['level']}"
        m = df[s["characteristic"]].astype(str) == str(s["level"])
        g = df[m]
        r = {"segment": label, "verdict": s["verdict"], "n": len(g), "rate": g["is_canceled"].mean()}
        if "lead_time" in g:
            r["median_lead_time_days"] = g["lead_time"].median()
        for feat in COMPOSITION_FEATURES:
            if feat in g and feat != s["characteristic"]:
                top = g[feat].astype(str).value_counts(normalize=True)
                r[f"top_{feat}"], r[f"top_{feat}_share"] = top.index[0], top.iloc[0]
        comp.append(r)
        if s["verdict"] == "high-risk":
            masks[label] = m
    # always a header, even with nothing flagged, so readers never get an empty file (as M23)
    (pd.DataFrame(comp) if comp else pd.DataFrame(columns=["segment", "verdict", "n", "rate"])).to_csv(
        run / "flag_composition.csv", index=False)
    pairs = [{"segment_a": a, "segment_b": b, "n_a": int(ma.sum()),
              "share_of_a_in_b": float((ma & mb).sum() / ma.sum())}
             for a, ma in masks.items() for b, mb in masks.items() if a != b and a.split(" = ")[0] != b.split(" = ")[0]]
    pd.DataFrame(pairs, columns=["segment_a", "segment_b", "n_a", "share_of_a_in_b"]).to_csv(
        run / "flag_overlap.csv", index=False)


def _deposit_composition(df: pd.DataFrame, run) -> None:
    if "deposit_type" not in df:
        return
    # one row per deposit type as recorded, before pooling, so a pooled "Other" cannot hide which type it
    # is (M22); segment_level says which segment of segments.csv the row belongs to
    by = "deposit_type_raw" if "deposit_type_raw" in df else "deposit_type"
    rows = []
    for level, g in df.groupby(by):
        r = {"deposit_type": level, "segment_level": g["deposit_type"].iloc[0], "n": len(g),
             "cancel_rate": g["is_canceled"].mean()}
        if "lead_time" in g:
            r["median_lead_time_days"] = g["lead_time"].median()
        for feat in ("market_segment", "distribution_channel", "customer_type"):
            if feat in g:
                top = g[feat].value_counts(normalize=True)
                r[f"top_{feat}"] = top.index[0]
                r[f"top_{feat}_share"] = top.iloc[0]
        if "is_dup" in g:
            r["duplicate_share"] = g["is_dup"].mean()
        rows.append(r)
    pd.DataFrame(rows).to_csv(run / "deposit_composition.csv", index=False)


def _figure(seg: pd.DataFrame, overall: float, run) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    show = seg[seg["verdict"].isin(["high-risk", "low-risk"])].copy()
    if show.empty:
        return
    show = show.sort_values("rate")
    labels = show["characteristic"] + " = " + show["level"]
    y = np.arange(len(show))
    colors = ["#c0392b" if v == "high-risk" else "#2471a3" for v in show["verdict"]]
    fig, ax = plt.subplots(figsize=(8, 0.32 * len(show) + 1.5))
    ax.barh(y, show["rate"] * 100, color=colors, alpha=0.85)
    ax.errorbar(show["rate"] * 100, y, xerr=[((show["rate"] - show["ci_low"]) * 100).clip(lower=0),
                                             ((show["ci_high"] - show["rate"]) * 100).clip(lower=0)],
                fmt="none", ecolor="black", capsize=2, lw=0.8)
    ax.axvline(overall * 100, color="grey", ls="--", lw=1)
    ax.set_yticks(y, labels, fontsize=8)
    ax.set_xlabel("Cancellation rate (%) with 95% CI; dashed line = overall")
    ax.set_title("Segments flagged high-risk (red) or low-risk (blue)", fontsize=10)
    fig.tight_layout()
    fig.savefig(run / "fig_segments.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit("usage: segments.py <run_dir> [--dedup]")
    segments(args[0], dedup="--dedup" in args)
