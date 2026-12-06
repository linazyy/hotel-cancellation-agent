"""Adjusted check: does a flagged link hold when other characteristics are held equal?

    .venv/bin/python src/cancel_agent/model.py <run_dir>

For every high-risk / low-risk segment (plan.md, method item 5), fits one
logistic regression of cancellation on an indicator for that segment plus all
other segment characteristics (the segment's own characteristic is left out),
with HC1 robust errors, and reports the average marginal effect (AME) of the
indicator in percentage points. Associational only: not a causal effect.

Control levels that would stop the fit (M35): in each control, a level with fewer than
CONFIG["rare_level_min_n"] bookings, or whose bookings all cancel or all do not, is merged into
that control's most common level, for the model only. One such level (a pooled "Other" channel
with 1 booking, not cancelled) kept 21 of 23 fits in run A from converging. Merged levels are
listed per row in `merged_controls`. Segments, rates and n are unchanged.

Writes <run_dir>/adjusted.csv; `status` is "ok" only for a fit that converged.
"""
from __future__ import annotations

import sys
import warnings

import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import rel_path, run_paths  # noqa: E402
from contract import CONFIG, SEGMENT_FEATURES  # noqa: E402

NOT_CONVERGED = "not estimable (model did not converge)"
NO_CI = "not estimable (no confidence interval)"
MODEL_SPEC = "logit; HC1 robust errors; average marginal effect of the segment indicator (statsmodels)"
ADJUSTED_COLUMNS = ["segment", "kind", "n_in_segment", "raw_diff_vs_rest_pp", "ame_pp", "ame_ci_low_pp",
                    "ame_ci_high_pp", "ame_se_pp", "p_value", "converged", "n_controls", "merged_controls",
                    "holds_when_adjusted", "model", "status"]


def merge_problem_levels(d: pd.DataFrame, controls: list[str], min_n: int) -> tuple[pd.DataFrame, list[str]]:
    """For the model only: merge, into each control's most common level, every level with fewer than min_n
    rows or with an outcome that never varies (all cancelled or none). Such a level predicts its rows
    perfectly, its coefficient never settles and the fit does not converge (M35)."""
    merged = []
    for c in controls:
        g = d.groupby(c)["is_canceled"].agg(["size", "mean"])
        top = g["size"].idxmax()
        bad = [lv for lv, r in g.iterrows() if lv != top and (r["size"] < min_n or r["mean"] in (0.0, 1.0))]
        for lv in bad:
            r = g.loc[lv]
            merged.append(f"{c}={lv} (n {int(r['size'])}, {r['mean']:.1%} cancelled) into {top}")
        if bad:
            d[c] = d[c].where(~d[c].isin(bad), top)
    return d, merged


def adjusted_ame(df: pd.DataFrame, indicator: pd.Series, own_feature: str) -> dict:
    controls = [f for f in SEGMENT_FEATURES if f in df and f != own_feature and df[f].nunique() > 1]
    d = df[controls + ["is_canceled"]].copy()
    d, merged = merge_problem_levels(d, controls, int(CONFIG["rare_level_min_n"]))
    controls = [c for c in controls if d[c].nunique() > 1]
    d["seg"] = indicator.astype(int).values
    formula = "is_canceled ~ seg" + "".join(f" + C({c})" for c in controls)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = smf.logit(formula, data=d).fit(disp=0, maxiter=200, cov_type="HC1")
        me = res.get_margeff(at="overall", dummy=True).summary_frame()
    row = me.loc["seg"]
    ame, se = row["dy/dx"], row["Std. Err."]
    lo, hi = row["Conf. Int. Low"], row["Cont. Int. Hi."]
    return {"ame_pp": ame * 100, "ame_ci_low_pp": lo * 100, "ame_ci_high_pp": hi * 100,
            "ame_se_pp": se * 100, "p_value": row["Pr(>|z|)"], "converged": bool(res.mle_retvals["converged"]),
            "n_controls": len(controls), "merged_controls": "; ".join(merged), "model": MODEL_SPEC}


def holds_when_adjusted(r: dict, raw_diff: float) -> str:
    """Does the raw link hold in the adjusted model? A model that did not converge, or has no CI, gives
    no answer: say so, instead of "CI includes 0" next to a CI that does not exist (M16)."""
    if not r["converged"]:
        return NOT_CONVERGED
    if pd.isna(r["ame_ci_low_pp"]) or pd.isna(r["ame_ci_high_pp"]):
        return NO_CI
    same_sign = (r["ame_pp"] > 0) == (raw_diff > 0)
    excl0 = r["ame_ci_low_pp"] > 0 or r["ame_ci_high_pp"] < 0
    return "yes" if same_sign and excl0 else ("reverses" if excl0 else "no (CI includes 0)")


def model(run_dir) -> pd.DataFrame:
    paths = run_paths(run_dir)
    df = pd.read_csv(paths["derived"] / "clean.csv", low_memory=False)
    seg = pd.read_csv(paths["run"] / "segments.csv")
    overall = df["is_canceled"].mean()
    for f in SEGMENT_FEATURES:
        if f in df:
            df[f] = df[f].astype(str)

    jobs = []
    for _, r in seg[seg["verdict"].isin(["high-risk", "low-risk"])].iterrows():
        jobs.append((f"{r['characteristic']} = {r['level']}", r["characteristic"],
                     df[r["characteristic"]] == str(r["level"]), r["verdict"]))

    rows = []
    for label, own, ind, kind in jobs:
        raw_diff = (df.loc[ind, "is_canceled"].mean() - df.loc[~ind, "is_canceled"].mean()) * 100
        base = {"segment": label, "kind": kind, "n_in_segment": int(ind.sum()),
                "raw_diff_vs_rest_pp": raw_diff}
        try:
            r = adjusted_ame(df, ind, own)
            r["holds_when_adjusted"] = holds_when_adjusted(r, raw_diff)
            rows.append({**base, **r, "status": "ok" if r["converged"] else "did not converge"})
        except Exception as e:  # report, never hide
            rows.append({**base, "status": f"failed: {type(e).__name__}: {e}"[:200]})
        print(f"[adjusted] {label}: raw {raw_diff:+.1f} pp vs rest; "
              f"adjusted {rows[-1].get('ame_pp', float('nan')):+.1f} pp ({rows[-1]['status']})")
    # always write the header: with no flagged segment the file had no columns at all, and the report
    # draft and report_check crashed reading it (M23)
    out = pd.DataFrame(rows) if rows else pd.DataFrame(columns=ADJUSTED_COLUMNS)
    out.to_csv(paths["run"] / "adjusted.csv", index=False)
    n_conv = int((out["status"] == "ok").sum()) if len(out) else 0
    print(f"wrote {rel_path(paths['run'] / 'adjusted.csv')} ({len(out)} adjusted checks, {n_conv} converged; "
          f"overall rate {overall:.3f})")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: model.py <run_dir>")
    model(sys.argv[1])
