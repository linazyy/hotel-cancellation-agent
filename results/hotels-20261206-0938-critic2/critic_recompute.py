"""Critic's independent recomputation for run hotels-20261206-0938-critic2.

Reads only the columns mapped in mapping.json `fields`, codes the outcome from
`positive_values`, applies the row filters described in report.md / assumptions.md,
and recomputes the overall rate and every high-risk and low-risk segment.
Written by the critic; does not import any pipeline code.
"""
import json
import math
import sys
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parent
ROOT = RUN.parent.parent
mapping = json.loads((RUN / "mapping.json").read_text())
config = json.loads((RUN / "config.json").read_text())

fields = mapping["fields"]
col = {k: v["column"] for k, v in fields.items()}
assert not set(col.values()) & set(mapping.get("dropped_pii", [])), "mapped column is in dropped_pii"
src = ROOT / mapping["source_file"]
df = pd.read_csv(src, usecols=sorted(set(col.values())))
df = df.rename(columns={v: k for k, v in col.items()})
print(f"loaded {len(df):,} rows, {df.shape[1]} mapped columns")

# outcome coding
pos = fields["is_canceled"]["positive_values"]
pos_str = {str(p) for p in pos}
raw_out = df["is_canceled"]
out_missing = raw_out.isna()
df["y"] = raw_out.astype(str).str.strip().isin(pos_str) | raw_out.isin(pos)
df["y"] = df["y"].astype(int)
print("distinct outcome values:", sorted(raw_out.dropna().unique().tolist()))
print(f"positive rows before filters: {int(df['y'].sum()):,}")

filters = []


def apply(mask_drop, reason):
    global df
    before = len(df)
    df = df[~mask_drop].copy()
    filters.append({"reason": reason, "before": before, "after": len(df), "removed": before - len(df)})
    print(f"{reason}: {before:,} -> {len(df):,} (removed {before - len(df):,})")


apply(df["is_canceled"].isna(), "outcome missing")
apply(df[["adults", "children", "babies"]].isna().any(axis=1), "missing adults/children/babies")
apply((df["adults"] + df["children"] + df["babies"]) < 1, "party size 0")
apply(df["adr"].isna() | (df["adr"] < 0), "adr missing or negative")
apply(df["adr"] > config["adr_max"], f"adr above {config['adr_max']}")
apply(df["lead_time"].isna() | (df["lead_time"] < 0), "lead time missing or negative")

n = len(df)
k = int(df["y"].sum())
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["party_size"] = df["adults"] + df["children"] + df["babies"]
df["rev"] = df["adr"] * df["nights"]
rev_risk = float(df.loc[df["y"] == 1, "rev"].sum())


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
print(f"\nrows analysed {n:,}; cancelled {k:,}; rate {overall:.4%} CI [{lo:.4%}, {hi:.4%}]; revenue at risk {rev_risk:,.2f}")

# bins (labels as in report and config)
def cut(series, edges, labels):
    return pd.cut(series, bins=[-math.inf] + edges[1:] + [math.inf], right=True, labels=labels).astype(str)


lt = config["lead_time_bins"]
df["lead_time_bin"] = cut(df["lead_time"], lt, ["0-7", "8-30", "31-90", "91-180", "181-365", ">365"])
df["adr_bin"] = cut(df["adr"], config["adr_bins"], ["0-50", "51-100", "101-150", "151-200", ">200"])
df["nights_bin"] = cut(df["nights"], config["nights_bins"], ["0-2", "3-4", "5-7", ">7"])
df["party_size_bin"] = df["party_size"].clip(upper=4).astype(int).astype(str).replace({"4": "4+"})


def count_bin(s):
    return s.clip(upper=2).astype(int).astype(str).replace({"2": "2+"})


df["special_requests_bin"] = count_bin(df["special_requests"])
df["previous_cancellations_bin"] = count_bin(df["previous_cancellations"])
df["previous_bookings_not_canceled_bin"] = count_bin(df["previous_bookings_not_canceled"])
df["is_repeated_guest"] = df["is_repeated_guest"].map({1: "Yes", 0: "No"}).fillna(df["is_repeated_guest"].astype(str))

cats = ["hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type", "meal", "arrival_month"]
for c in cats:
    s = df[c].fillna("Unknown").astype(str).str.strip()
    vc = s.value_counts()
    rare = vc[vc < config["rare_level_min_n"]].index
    df[c] = s.where(~s.isin(rare), "Other")

chars = ["hotel", "lead_time_bin", "deposit_type", "market_segment", "distribution_channel", "customer_type",
         "is_repeated_guest", "previous_cancellations_bin", "previous_bookings_not_canceled_bin", "meal",
         "special_requests_bin", "arrival_month", "adr_bin", "nights_bin", "party_size_bin"]

thr = config["flag_threshold_pp"] / 100
min_n = config["min_n"]
segs = []
sums = {}
for c in chars:
    g = df.groupby(c).agg(n=("y", "size"), k=("y", "sum"))
    sums[c] = int(g["n"].sum())
    for lvl, r in g.iterrows():
        nn, kk = int(r["n"]), int(r["k"])
        rate = kk / nn
        cl, ch = wilson(kk, nn)
        if nn < min_n:
            v = "too small to judge"
        elif rate >= overall + thr and cl > overall:
            v = "high-risk"
        elif rate <= overall - thr and ch < overall:
            v = "low-risk"
        else:
            v = "not flagged"
        rv = float(df.loc[(df[c] == lvl) & (df["y"] == 1), "rev"].sum())
        segs.append({"segment": f"{c} = {lvl}", "n": nn, "cancellations": kk, "rate": rate, "ci_low": cl,
                     "ci_high": ch, "diff_pp": (rate - overall) * 100, "revenue_at_risk": round(rv, 2), "verdict": v})

segs_df = pd.DataFrame(segs)
counts = segs_df["verdict"].value_counts().to_dict()
print("\nsegment sizes per characteristic (should all equal rows analysed):")
for c, s in sums.items():
    print(f"  {c}: {s:,} {'OK' if s == n else 'MISMATCH'}")
print("\nverdict counts:", counts, "total", len(segs_df))
flagged = segs_df[segs_df["verdict"].isin(["high-risk", "low-risk"])].sort_values(["verdict", "rate"], ascending=[True, False])
print("\nhigh-risk and low-risk segments:")
for _, r in flagged.iterrows():
    print(f"  {r['verdict']:9s} {r['segment']:45s} n={r['n']:>7,} rate={r['rate']:.2%} "
          f"CI [{r['ci_low']:.2%}, {r['ci_high']:.2%}] diff={r['diff_pp']:+.1f}pp rev={r['revenue_at_risk']:,.0f}")

# duplicates among the mapped columns only (informational: the pipeline's definition uses all 32 columns)
dup_mapped = int(df.duplicated(subset=list(col.keys())).sum())
print(f"\nexact duplicates on the {len(col)} mapped columns only (rows analysed): {dup_mapped:,}")

res = {
    "rows_loaded": int(filters[0]["before"]),
    "filters": filters,
    "rows_analysed": n,
    "cancellations": k,
    "overall_rate": overall,
    "overall_ci": [lo, hi],
    "revenue_at_risk": round(rev_risk, 2),
    "segment_size_sums": sums,
    "verdict_counts": counts,
    "segments_tested": len(segs_df),
    "flagged_segments": flagged.to_dict(orient="records"),
    "all_segments": segs_df.to_dict(orient="records"),
    "duplicates_on_mapped_columns_only": dup_mapped,
}
(RUN / "critic_recompute.json").write_text(json.dumps(res, indent=2, default=str))
print(f"\nwrote {RUN / 'critic_recompute.json'}")
