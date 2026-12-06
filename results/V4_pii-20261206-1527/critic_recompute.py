"""Critic's independent recomputation for run V4_pii-20261206-1527.

Reads only the columns mapped in mapping.json `fields` (never `dropped_pii`),
applies the row filters described in report.md / assumptions.md, and recomputes
the overall rate and every high-risk and low-risk segment in the report.
Writes critic_recompute.json next to this script.
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parent
ROOT = RUN.parent.parent
mapping = json.loads((RUN / "mapping.json").read_text())
config = json.loads((RUN / "config.json").read_text())

src = ROOT / mapping["source_file"]
fields = mapping["fields"]
col = {k: v["column"] for k, v in fields.items()}
pii = set(mapping["dropped_pii"])
usecols = sorted(set(col.values()))
assert not (set(usecols) & pii), "a mapped column is personal data"

# Column names only (no values) to check "Other columns in your data".
header = list(pd.read_csv(src, nrows=0).columns)

df = pd.read_csv(src, usecols=usecols)
print(f"loaded {len(df)} rows, {len(usecols)} mapped columns")
log = []


def step(name, mask_keep, reason):
    global df
    before = len(df)
    df = df[mask_keep].copy()
    log.append({"step": name, "before": before, "after": len(df), "removed": before - len(df), "reason": reason})
    print(f"{name}: {before} -> {len(df)} (removed {before - len(df)}): {reason}")


# outcome
pos = fields["is_canceled"]["positive_values"]
step("outcome_missing", df[col["is_canceled"]].notna(), "outcome missing")
df["y"] = df[col["is_canceled"]].isin(pos).astype(int)

party_cols = [col["adults"], col["children"], col["babies"]]
step("party_missing", df[party_cols].notna().all(axis=1), "missing adults/children/babies")
df["party"] = df[party_cols].sum(axis=1)
step("party_zero", df["party"] >= 1, "0 guests")
step("adr_invalid", df[col["adr"]].notna() & (df[col["adr"]] >= 0), "adr missing or negative")
step("adr_extreme", df[col["adr"]] <= config["adr_max"], "adr above 5000")
step("lead_time_invalid", df[col["lead_time"]].notna() & (df[col["lead_time"]] >= 0), "lead time missing or negative")

N = len(df)
df["nights"] = df[col["weekend_nights"]] + df[col["week_nights"]]
df["rev"] = df[col["adr"]] * df["nights"]


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


k = int(df["y"].sum())
overall = k / N
lo, hi = wilson(k, N)
rar = float((df["rev"] * df["y"]).sum())
print(f"overall: {k}/{N} = {overall:.4%} CI [{lo:.4%}, {hi:.4%}], revenue at risk {rar:,.2f}")

# bins
lt = df[col["lead_time"]]
df["lead_time_bin"] = pd.cut(lt, [-0.1, 7, 30, 90, 180, 365, np.inf],
                             labels=["0-7", "8-30", "31-90", "91-180", "181-365", ">365"]).astype(str)
a = df[col["adr"]]
df["adr_bin"] = pd.cut(a, [-0.1, 50, 100, 150, 200, np.inf],
                       labels=["0-50", ">50-100", ">100-150", ">150-200", ">200"]).astype(str)


def cnt_bin(s):
    return np.where(s == 0, "0", np.where(s == 1, "1", "2+"))


df["special_requests_bin"] = cnt_bin(df[col["special_requests"]])
df["previous_cancellations_bin"] = cnt_bin(df[col["previous_cancellations"]])
df["previous_bookings_not_canceled_bin"] = cnt_bin(df[col["previous_bookings_not_canceled"]])
df["is_repeated_guest"] = np.where(df[col["is_repeated_guest"]] == 1, "Yes", "No")
for c in ["deposit_type", "market_segment", "distribution_channel", "customer_type", "meal"]:
    s = df[col[c]].fillna("Unknown").astype(str)
    vc = s.value_counts()
    rare = vc[vc < config["rare_level_min_n"]].index
    df[c] = s.where(~s.isin(rare), "Other")

segments = [
    ("special_requests_bin", "0"), ("lead_time_bin", "181-365"), ("deposit_type", "Non Refund"),
    ("market_segment", "Groups"), ("previous_cancellations_bin", "1"), ("lead_time_bin", ">365"),
    ("lead_time_bin", "0-7"), ("is_repeated_guest", "Yes"), ("market_segment", "Direct"),
    ("distribution_channel", "Direct"), ("market_segment", "Corporate"), ("adr_bin", "0-50"),
    ("special_requests_bin", "2+"), ("special_requests_bin", "1"), ("distribution_channel", "Corporate"),
    ("customer_type", "Transient-Party"),
]
out_seg = []
for ch, lv in segments:
    m = df[ch] == lv
    n = int(m.sum())
    kk = int(df.loc[m, "y"].sum())
    r = kk / n
    l, h = wilson(kk, n)
    diff = (r - overall) * 100
    if n < config["min_n"]:
        verdict = "too small to judge"
    elif diff >= config["flag_threshold_pp"] and l > overall:
        verdict = "high-risk"
    elif diff <= -config["flag_threshold_pp"] and h < overall:
        verdict = "low-risk"
    else:
        verdict = "not flagged"
    seg_rar = float(df.loc[m & (df["y"] == 1), "rev"].sum())
    out_seg.append({"segment": f"{ch} = {lv}", "n": n, "cancellations": kk, "rate": r,
                    "ci_low": l, "ci_high": h, "diff_pp": diff, "revenue_at_risk": seg_rar,
                    "verdict": verdict})
    print(f"{ch} = {lv}: n={n} k={kk} rate={r:.4%} CI[{l:.4%},{h:.4%}] diff={diff:+.2f}pp rar={seg_rar:,.2f} {verdict}")

# sums of segment sizes per characteristic
sums = {}
for ch in ["lead_time_bin", "adr_bin", "special_requests_bin", "previous_cancellations_bin",
           "previous_bookings_not_canceled_bin", "is_repeated_guest", "deposit_type", "market_segment",
           "distribution_channel", "customer_type", "meal", col["hotel"], col["arrival_month"]]:
    sums[ch] = int(df[ch].value_counts().sum())

# extreme-rate check (leakage suspects) over all categorical levels I can form
extreme = []
for ch in list(sums):
    g = df.groupby(ch)["y"].agg(["size", "mean"])
    for lv, row in g.iterrows():
        if row["size"] >= 400 and row["mean"] in (0.0, 1.0):
            extreme.append(f"{ch} = {lv} (n {int(row['size'])}, rate {row['mean']:.0%})")

# booked-nights sanity: a total-stay column would be 0 for cancelled rows
zero_nights = df.groupby("y")["nights"].apply(lambda s: float((s == 0).mean())).to_dict()

# duplicates on analysed columns only (the critic cannot read the other columns)
dup_analysed = int(df.duplicated(subset=usecols).sum())

mapped_or_excluded = (set(usecols) | pii | set(mapping["excluded_leakage"]) | set(mapping["excluded_post_booking"]))
unused = [c for c in header if c not in mapped_or_excluded]

result = {
    "source_file": mapping["source_file"],
    "columns_read": usecols,
    "filters": log,
    "rows_analysed": N,
    "cancellations": k,
    "overall_rate": overall,
    "overall_ci": [lo, hi],
    "revenue_at_risk": rar,
    "segments": out_seg,
    "segment_size_sums": sums,
    "extreme_rate_segments_n400": extreme,
    "share_zero_nights_by_outcome": {str(kk_): v for kk_, v in zero_nights.items()},
    "duplicates_on_analysed_columns": dup_analysed,
    "file_columns": len(header),
    "columns_neither_mapped_nor_excluded": unused,
}
(RUN / "critic_recompute.json").write_text(json.dumps(result, indent=2))
print(json.dumps({k_: v for k_, v in result.items() if k_ != "segments"}, indent=2))
