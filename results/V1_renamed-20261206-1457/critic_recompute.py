"""Critic's independent recomputation for run V1_renamed-20261206-1457.

Reads only the columns mapped in mapping.json (fields), codes the outcome from
positive_values, applies the row filters described in report.md / assumptions.md,
and recomputes the overall rate, revenue at risk and every segment (with Wilson CI
and the decision rule stated in the report). Writes critic_recompute.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parent
ROOT = RUN.parent.parent

mapping = json.loads((RUN / "mapping.json").read_text())
config = json.loads((RUN / "config.json").read_text())
fields = mapping["fields"]
col = {k: v["column"] for k, v in fields.items()}
src = ROOT / mapping["source_file"]

# header only (column names, no values) to check the unused-column list
header = list(pd.read_csv(src, nrows=0).columns)

usecols = sorted(set(col.values()))
raw = pd.read_csv(src, usecols=usecols)
df = pd.DataFrame({k: raw[c] for k, c in col.items()})
n_loaded = len(df)
print(f"loaded {n_loaded} rows, {len(usecols)} mapped columns")

log = []


def step(name, mask_keep, reason):
    global df
    before = len(df)
    df = df[mask_keep].copy()
    log.append({"step": name, "before": before, "after": len(df), "removed": before - len(df), "reason": reason})
    print(f"{name}: {before} -> {len(df)} (removed {before - len(df)}): {reason}")


pos = set(fields["is_canceled"]["positive_values"])
step("outcome_missing", df["is_canceled"].notna(), "outcome missing")
df["y"] = df["is_canceled"].isin(pos).astype(int)
party_cols = ["adults", "children", "babies"]
step("party_missing", df[party_cols].notna().all(axis=1), "missing adults/children/babies")
df["party"] = df[party_cols].sum(axis=1)
step("party_zero", df["party"] > 0, "0 guests")
step("adr_invalid", df["adr"].notna() & (df["adr"] >= 0), "adr missing or negative")
step("adr_extreme", df["adr"] <= config["adr_max"], "adr above cut-off")
step("lead_time_invalid", df["lead_time"].notna() & (df["lead_time"] >= 0), "lead time missing or negative")

N = len(df)
K = int(df["y"].sum())
p0 = K / N
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["rev"] = df["adr"] * df["nights"]
rev_at_risk = float(df.loc[df["y"] == 1, "rev"].sum())


def wilson(k, n, z=1.959963984540054):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


lo0, hi0 = wilson(K, N)
print(f"rows {N}, cancelled {K}, rate {p0:.4%} CI [{lo0:.4%}, {hi0:.4%}], revenue at risk {rev_at_risk:,.2f}")


# --- bins (own code, labels as in the report) ---
def lead_bin(x):
    if x <= 7: return "0-7"
    if x <= 30: return "8-30"
    if x <= 90: return "31-90"
    if x <= 180: return "91-180"
    if x <= 365: return "181-365"
    return ">365"


def adr_bin(x):
    if x <= 50: return "0-50"
    if x <= 100: return ">50-100"
    if x <= 150: return ">100-150"
    if x <= 200: return ">150-200"
    return ">200"


def nights_bin(x):
    if x <= 2: return "0-2"
    if x <= 4: return "3-4"
    if x <= 7: return "5-7"
    return ">7"


def count_bin(x):
    return "0" if x == 0 else ("1" if x == 1 else "2+")


def party_bin(x):
    return str(int(x)) if x < 4 else "4+"


months = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

seg = pd.DataFrame(index=df.index)
seg["hotel"] = df["hotel"].astype(str)
seg["lead_time_bin"] = df["lead_time"].map(lead_bin)
seg["deposit_type"] = df["deposit_type"].astype(str)
seg["market_segment"] = df["market_segment"].astype(str)
seg["distribution_channel"] = df["distribution_channel"].astype(str)
seg["customer_type"] = df["customer_type"].astype(str)
seg["is_repeated_guest"] = df["is_repeated_guest"].map({1: "Yes", 0: "No"}).fillna(df["is_repeated_guest"].astype(str))
seg["previous_cancellations_bin"] = df["previous_cancellations"].map(count_bin)
seg["previous_bookings_not_canceled_bin"] = df["previous_bookings_not_canceled"].map(count_bin)
seg["meal"] = df["meal"].astype(str)
seg["special_requests_bin"] = df["special_requests"].map(count_bin)
am = df["arrival_month"]
seg["arrival_month"] = am.map(lambda m: months[int(m) - 1]) if np.issubdtype(am.dtype, np.number) else am.astype(str)
seg["adr_bin"] = df["adr"].map(adr_bin)
seg["nights_bin"] = df["nights"].map(nights_bin)
seg["party_size_bin"] = df["party"].map(party_bin)

# pool rare categorical levels (< rare_level_min_n) into "Other"
for c in ["hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type", "meal"]:
    vc = seg[c].value_counts()
    rare = vc[vc < config["rare_level_min_n"]].index
    if len(rare):
        print(f"pooled into Other for {c}: {dict(vc[rare])}")
    seg.loc[seg[c].isin(rare), c] = "Other"

thr = config["flag_threshold_pp"] / 100
min_n = config["min_n"]
rows = []
sums = {}
for c in seg.columns:
    g = df.groupby(seg[c])
    sums[c] = int(g.size().sum())
    for lvl, sub in g:
        n = len(sub); k = int(sub["y"].sum()); r = k / n
        lo, hi = wilson(k, n)
        if n < min_n:
            v = "too small to judge"
        elif r >= p0 + thr and lo > p0:
            v = "high-risk"
        elif r <= p0 - thr and hi < p0:
            v = "low-risk"
        else:
            v = "not flagged"
        rows.append({"characteristic": c, "level": lvl, "n": n, "cancellations": k, "rate": r,
                     "ci_low": lo, "ci_high": hi, "diff_pp": (r - p0) * 100,
                     "revenue_at_risk": float(sub.loc[sub["y"] == 1, "rev"].sum()), "verdict": v})
segs = pd.DataFrame(rows)

# compare with the pipeline's segments.csv (consistency only; recomputation above is independent)
pipe = pd.read_csv(RUN / "segments.csv", dtype={"level": str})
m = segs.merge(pipe, on=["characteristic", "level"], how="outer", suffixes=("_critic", "_pipe"), indicator=True)
m["n_diff"] = m["n_critic"] - m["n_pipe"]
m["rate_diff_pp"] = (m["rate_critic"] - m["rate_pipe"]) * 100
m["rev_diff"] = m["revenue_at_risk_critic"] - m["revenue_at_risk_pipe"]
m["verdict_same"] = m["verdict_critic"] == m["verdict_pipe"]
mismatch = m[(m["_merge"] != "both") | (m["n_diff"] != 0) | (m["rate_diff_pp"].abs() > 0.1) | (~m["verdict_same"])]

# pipeline-file consistency checks
rate_in_ci = bool(((pipe["rate"] >= pipe["ci_low"]) & (pipe["rate"] <= pipe["ci_high"])).all())
pipe_sums = pipe.groupby("characteristic")["n"].sum().to_dict()

flagged = segs[segs["verdict"].isin(["high-risk", "low-risk"])].sort_values(["verdict", "revenue_at_risk"], ascending=[True, False])
counts = segs["verdict"].value_counts().to_dict()

# extra quantities used in the review
tato_share = float((seg["distribution_channel"] == "TA/TO").mean())
ext = segs[((segs["rate"] == 0) | (segs["rate"] == 1)) & (segs["n"] >= 400)]
dup_analysed = int(df[list(col.keys())].duplicated().sum())

used = set(col.values()) | set(mapping["excluded_leakage"]) | set(mapping["excluded_post_booking"]) | set(mapping["dropped_pii"])
unused_in_header = [h for h in header if h not in used]

out = {
    "filters": log,
    "rows_loaded": n_loaded,
    "rows_analysed": N,
    "cancellations": K,
    "overall_rate_pct": round(p0 * 100, 3),
    "overall_ci_pct": [round(lo0 * 100, 3), round(hi0 * 100, 3)],
    "revenue_at_risk": round(rev_at_risk, 2),
    "verdict_counts": counts,
    "segments_tested": len(segs),
    "segment_sum_by_characteristic": sums,
    "pipeline_segment_sum_by_characteristic": {k: int(v) for k, v in pipe_sums.items()},
    "pipeline_rates_inside_ci": rate_in_ci,
    "flagged_segments": [
        {"segment": f"{r.characteristic} = {r.level}", "verdict": r.verdict, "n": int(r.n),
         "rate_pct": round(r.rate * 100, 3), "ci_pct": [round(r.ci_low * 100, 3), round(r.ci_high * 100, 3)],
         "diff_pp": round(r.diff_pp, 3), "revenue_at_risk": round(r.revenue_at_risk, 2)}
        for r in flagged.itertuples()
    ],
    "mismatches_vs_segments_csv": mismatch[["characteristic", "level", "n_critic", "n_pipe", "rate_diff_pp", "verdict_critic", "verdict_pipe", "_merge"]].astype(str).to_dict("records"),
    "max_abs_rate_diff_pp_vs_segments_csv": float(m["rate_diff_pp"].abs().max()),
    "max_abs_revenue_diff_vs_segments_csv": float(m["rev_diff"].abs().max()),
    "ta_to_share_all_rows_pct": round(tato_share * 100, 2),
    "segments_rate_0_or_100_with_n_ge_400": ext[["characteristic", "level", "n", "rate"]].to_dict("records"),
    "duplicate_rows_on_mapped_columns": dup_analysed,
    "file_columns": len(header),
    "columns_not_mapped_or_excluded": unused_in_header,
}
(RUN / "critic_recompute.json").write_text(json.dumps(out, indent=2, default=str))
print(json.dumps({k: v for k, v in out.items() if k not in ("filters",)}, indent=2, default=str))
