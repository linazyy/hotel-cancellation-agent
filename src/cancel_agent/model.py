"""Adjusted check: does a flagged link hold when other characteristics are held equal?

    .venv/bin/python src/cancel_agent/model.py <run_dir>

For every high-risk / low-risk segment (plan.md, method item 5), fits one
logistic regression of cancellation on an indicator for that segment plus all
other segment characteristics (the segment's own characteristic is left out),
with HC1 robust errors, and reports the average marginal effect (AME) of the
indicator in percentage points. Associational only: not a causal effect.
Writes <run_dir>/adjusted.csv.
"""
from __future__ import annotations

import sys
import warnings

import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import run_paths  # noqa: E402
from contract import SEGMENT_FEATURES  # noqa: E402


def adjusted_ame(df: pd.DataFrame, indicator: pd.Series, own_feature: str) -> dict:
    controls = [f for f in SEGMENT_FEATURES if f in df and f != own_feature and df[f].nunique() > 1]
    d = df[controls + ["is_canceled"]].copy()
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
            "n_controls": len(controls)}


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
            same_sign = (r["ame_pp"] > 0) == (raw_diff > 0)
            excl0 = r["ame_ci_low_pp"] > 0 or r["ame_ci_high_pp"] < 0
            r["holds_when_adjusted"] = "yes" if same_sign and excl0 else (
                "reverses" if excl0 else "no (CI includes 0)")
            rows.append({**base, **r, "status": "ok"})
        except Exception as e:  # report, never hide
            rows.append({**base, "status": f"failed: {type(e).__name__}: {e}"[:200]})
        print(f"[adjusted] {label}: raw {raw_diff:+.1f} pp vs rest; "
              f"adjusted {rows[-1].get('ame_pp', float('nan')):+.1f} pp ({rows[-1]['status']})")
    out = pd.DataFrame(rows)
    out.to_csv(paths["run"] / "adjusted.csv", index=False)
    print(f"wrote {paths['run'] / 'adjusted.csv'} ({len(out)} adjusted checks; overall rate {overall:.3f})")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: model.py <run_dir>")
    model(sys.argv[1])
