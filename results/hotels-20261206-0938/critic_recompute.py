"""Critic's independent recomputation for run hotels-20261206-0938.

Reads only the columns mapped in mapping.json `fields`, codes the outcome,
applies the row filters described in report.md / assumptions.md, and
recomputes the overall rate and every high-risk / low-risk segment shown in
the report. Writes critic_recompute.json next to this file.
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[1]

mapping = json.loads((RUN / "mapping.json").read_text())
config = json.loads((RUN / "config.json").read_text())
fields = mapping["fields"]
col = {k: v["column"] for k, v in fields.items()}
assert not mapping["dropped_pii"], "unexpected PII list; would need to exclude"
usecols = sorted(set(col.values()))

src = ROOT / mapping["source_file"]
df = pd.read_csv(src, usecols=usecols)
print(f"loaded {len(df)} rows, {len(usecols)} mapped columns")

# 1. outcome
pos = fields["is_canceled"]["positive_values"]
raw_out = df[col["is_canceled"]]
y = raw_out.isin(pos) | raw_out.astype(str).isin([str(p) for p in pos])
df["y"] = y.astype(int)
print(f"distinct outcome values: {sorted(raw_out.dropna().unique().tolist())}; "
      f"positive rows before filters: {int(df['y'].sum())}")

# 2. filters, each with a reason
filters = []


def apply(mask_keep, reason):
    global df
    before = len(df)
    df = df[mask_keep].copy()
    filters.append({"reason": reason, "before": before, "after": len(df),
                    "removed": before - len(df)})
    print(f"{reason}: {before} -> {len(df)} (removed {before - len(df)})")


apply(raw_out.loc[df.index].notna(), "outcome missing")
party = [col["adults"], col["children"], col["babies"]]
apply(df[party].notna().all(axis=1), "missing adults/children/babies")
df["party_size"] = df[party].sum(axis=1)
apply(df["party_size"] >= 1, "party size 0")
adr = col["adr"]
apply(df[adr].notna() & (df[adr] >= 0), "adr missing or negative")
apply(df[adr] <= config["adr_max"], "adr above 5000")
lt = col["lead_time"]
apply(df[lt].notna() & (df[lt] >= 0), "lead time missing or negative")

n = len(df)
k = int(df["y"].sum())
df["nights"] = df[col["weekend_nights"]] + df[col["week_nights"]]
df["rev"] = df[adr] * df["nights"]


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


overall = k / n
lo, hi = wilson(k, n)
rev_total = float(df.loc[df["y"] == 1, "rev"].sum())
print(f"\nrows analysed {n}, cancellations {k}, rate {overall:.4%} "
      f"CI [{lo:.4%}, {hi:.4%}], revenue at risk {rev_total:,.2f}")


# 3. bins (labels as in the report and config.json)
def cut_right(x, edges, labels):
    return pd.cut(x, bins=[-np.inf] + edges[1:] + [np.inf], labels=labels,
                  right=True).astype(str)


df["lead_time_bin"] = cut_right(df[lt], config["lead_time_bins"],
                                ["0-7", "8-30", "31-90", "91-180", "181-365", ">365"])
df["adr_bin"] = cut_right(df[adr], config["adr_bins"],
                          ["0-50", "51-100", "101-150", "151-200", ">200"])
df["nights_bin"] = cut_right(df["nights"], config["nights_bins"],
                             ["0-2", "3-4", "5-7", ">7"])


def count_bin(x, top):
    return np.where(x >= top, f"{top}+", x.astype(int).astype(str))


df["party_size_bin"] = np.where(df["party_size"] >= 4, "4+",
                                df["party_size"].astype(int).astype(str))
df["special_requests_bin"] = count_bin(df[col["special_requests"]], 2)
df["previous_cancellations_bin"] = count_bin(df[col["previous_cancellations"]], 2)
df["previous_bookings_not_canceled_bin"] = count_bin(
    df[col["previous_bookings_not_canceled"]], 2)
df["is_repeated_guest"] = np.where(df[col["is_repeated_guest"]] == 1, "Yes", "No")

for c in ["deposit_type", "market_segment", "distribution_channel",
          "customer_type", "meal", "hotel"]:
    s = df[col[c]].fillna("Unknown").astype(str)
    counts = s.value_counts()
    rare = counts[counts < config["rare_level_min_n"]].index
    df[c] = s.where(~s.isin(rare), "Other")

# 4. segments reported as high-risk or low-risk (plus too-small list)
segments = [
    ("special_requests_bin", "0"), ("lead_time_bin", "181-365"),
    ("deposit_type", "Non Refund"), ("market_segment", "Groups"),
    ("previous_cancellations_bin", "1"), ("lead_time_bin", ">365"),
    ("meal", "FB"), ("previous_cancellations_bin", "2+"),
    ("previous_bookings_not_canceled_bin", "1"),
    ("previous_bookings_not_canceled_bin", "2+"), ("lead_time_bin", "0-7"),
    ("customer_type", "Group"), ("market_segment", "Complementary"),
    ("is_repeated_guest", "Yes"), ("market_segment", "Direct"),
    ("distribution_channel", "Direct"), ("market_segment", "Corporate"),
    ("special_requests_bin", "2+"), ("adr_bin", "0-50"),
    ("special_requests_bin", "1"), ("distribution_channel", "Corporate"),
    ("meal", "Undefined"), ("customer_type", "Transient-Party"),
    ("deposit_type", "Refundable"), ("market_segment", "Aviation"),
    ("distribution_channel", "GDS"), ("distribution_channel", "Other"),
]


def verdict(k_, n_, p0, thr=config["flag_threshold_pp"] / 100, min_n=config["min_n"]):
    if n_ < min_n:
        return "too small to judge"
    r = k_ / n_
    l_, h_ = wilson(k_, n_)
    if r >= p0 + thr and l_ > p0:
        return "high-risk"
    if r <= p0 - thr and h_ < p0:
        return "low-risk"
    return "not flagged"


out_segments = []
print("\nsegment | n | cancels | rate | CI | diff pp | revenue at risk | verdict")
for c, lvl in segments:
    m = df[c] == lvl
    n_ = int(m.sum())
    k_ = int(df.loc[m, "y"].sum())
    r = k_ / n_ if n_ else float("nan")
    l_, h_ = wilson(k_, n_)
    rev = float(df.loc[m & (df["y"] == 1), "rev"].sum())
    v = verdict(k_, n_, overall)
    out_segments.append({"segment": f"{c} = {lvl}", "n": n_, "cancellations": k_,
                         "rate": r, "ci_low": l_, "ci_high": h_,
                         "diff_pp": (r - overall) * 100, "revenue_at_risk": rev,
                         "verdict": v})
    print(f"{c} = {lvl} | {n_} | {k_} | {r:.4%} | [{l_:.4%}, {h_:.4%}] | "
          f"{(r - overall) * 100:+.2f} | {rev:,.2f} | {v}")

# 5. consistency: segment sizes per characteristic sum to rows analysed
chars = ["hotel", "lead_time_bin", "deposit_type", "market_segment",
         "distribution_channel", "customer_type", "is_repeated_guest",
         "previous_cancellations_bin", "previous_bookings_not_canceled_bin",
         "meal", "special_requests_bin", "adr_bin", "nights_bin", "party_size_bin"]
month = col["arrival_month"]
df["arrival_month"] = df[month].astype(str)
chars.append("arrival_month")
level_counts = {c: df[c].value_counts().to_dict() for c in chars}
n_levels = sum(len(v) for v in level_counts.values())
print(f"\ncharacteristics: {len(chars)}, total levels (segments): {n_levels}")

# full verdict tally over all segments, for the 8/15/41/4 count
tally = {}
for c in chars:
    for lvl in level_counts[c]:
        m = df[c] == lvl
        v = verdict(int(df.loc[m, "y"].sum()), int(m.sum()), overall)
        tally[v] = tally.get(v, 0) + 1
print(f"verdict tally: {tally}")

# leakage screen: segments with exactly 0% or 100% and n >= 400
leak = []
for c in chars:
    for lvl, cnt in level_counts[c].items():
        if cnt >= 400:
            r = df.loc[df[c] == lvl, "y"].mean()
            if r in (0.0, 1.0):
                leak.append(f"{c} = {lvl}")
print(f"0%/100% segments with n>=400: {leak or 'none'}")

result = {
    "filters": filters,
    "rows_analysed": n,
    "cancellations": k,
    "overall_rate": overall,
    "overall_ci": [lo, hi],
    "revenue_at_risk_total": rev_total,
    "segments": out_segments,
    "segments_tested": n_levels,
    "verdict_tally": tally,
    "level_counts": {c: {str(a): int(b) for a, b in v.items()} for c, v in level_counts.items()},
    "leakage_suspects_0_or_100": leak,
    "not_recomputed": "duplicate-row checks: they need all 32 columns, and the critic may read only the mapped ones",
}
(RUN / "critic_recompute.json").write_text(json.dumps(result, indent=2))
print(f"\nwrote {RUN / 'critic_recompute.json'}")
