"""Critic's independent recomputation for this run.

Reads only the columns mapped in mapping.json (fields), codes the outcome from
positive_values, applies the row filters described in report.md / assumptions.md
in my own code, and recomputes the overall rate and every high-risk and low-risk
segment listed in report.md. Writes critic_recompute.json next to this script.
Does not import any pipeline code.
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

RUN = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(RUN, "..", ".."))

mapping = json.load(open(os.path.join(RUN, "mapping.json")))
config = json.load(open(os.path.join(RUN, "config.json")))
fields = mapping["fields"]
col = {k: v["column"] for k, v in fields.items()}
assert not set(col.values()) & set(mapping.get("dropped_pii", []))

src = os.path.join(ROOT, mapping["source_file"])
df = pd.read_csv(src, usecols=sorted(set(col.values())))
df = df.rename(columns={v: k for k, v in col.items()})
print(f"loaded {len(df):,} rows, {df.shape[1]} mapped columns")

# outcome
pos = fields["is_canceled"]["positive_values"]
pos_str = {str(p) for p in pos}
df["y"] = df["is_canceled"].astype(str).isin(pos_str).astype(int)
raw_positive = int(df["y"].sum())
print(f"raw positive rows: {raw_positive:,}")

# filters (in report order)
filters = []
def step(name, mask_keep, reason):
    global df
    before = len(df)
    df = df[mask_keep].copy()
    filters.append({"step": name, "before": before, "after": len(df),
                    "removed": before - len(df), "reason": reason})
    print(f"{name}: {before:,} -> {len(df):,} (removed {before-len(df):,}; {reason})")

step("outcome_missing", df["is_canceled"].notna(), "outcome missing")
party = ["adults", "children", "babies"]
step("party_missing", df[party].notna().all(axis=1), "missing adults/children/babies")
step("party_zero", df[party].sum(axis=1) >= 1, "party size 0")
step("adr_invalid", df["adr"].notna() & (df["adr"] >= 0), "adr missing or negative")
step("adr_extreme", df["adr"] <= config["adr_max"], "adr above 5000")
step("lead_time_invalid", df["lead_time"].notna() & (df["lead_time"] >= 0), "lead time missing or negative")

N = len(df)
C = int(df["y"].sum())

def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

overall = C / N
olo, ohi = wilson(C, N)
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["rev"] = df["adr"] * df["nights"]
rev_at_risk = float(df.loc[df["y"] == 1, "rev"].sum())
print(f"rows {N:,}, cancellations {C:,}, rate {overall:.4%} CI {olo:.4%}-{ohi:.4%}, revenue at risk {rev_at_risk:,.2f}")

# bins (as labelled in the report and config)
def cut_labels(edges):
    labs = [f"{edges[0]}-{edges[1]}"] + [f"{edges[i]+1}-{edges[i+1]}" for i in range(1, len(edges) - 1)] + [f">{edges[-1]}"]
    return labs

def bin_num(s, edges):
    e = [-np.inf] + list(edges[1:]) + [np.inf]
    return pd.cut(s, bins=e, right=True, labels=cut_labels(edges)).astype(str)

df["lead_time_bin"] = bin_num(df["lead_time"], config["lead_time_bins"])
df["adr_bin"] = bin_num(df["adr"], config["adr_bins"])
df["nights_bin"] = bin_num(df["nights"], config["nights_bins"])
ps = df[party].sum(axis=1)
df["party_size_bin"] = np.where(ps >= 4, "4+", ps.astype(int).astype(str))
def count3(s):
    return np.where(s >= 2, "2+", s.astype(int).astype(str))
df["previous_cancellations_bin"] = count3(df["previous_cancellations"])
df["previous_bookings_not_canceled_bin"] = count3(df["previous_bookings_not_canceled"])
df["special_requests_bin"] = count3(df["special_requests"])
df["is_repeated_guest"] = df["is_repeated_guest"].map({1: "Yes", 0: "No"})
for c in ["hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type", "meal", "arrival_month"]:
    df[c] = df[c].fillna("Unknown").astype(str)
    vc = df[c].value_counts()
    rare = vc[vc < config["rare_level_min_n"]].index
    df.loc[df[c].isin(rare), c] = "Other"

chars = ["hotel", "lead_time_bin", "deposit_type", "market_segment", "distribution_channel",
         "customer_type", "is_repeated_guest", "previous_cancellations_bin",
         "previous_bookings_not_canceled_bin", "meal", "special_requests_bin", "arrival_month",
         "adr_bin", "nights_bin", "party_size_bin"]

thr = config["flag_threshold_pp"] / 100
min_n = config["min_n"]
segs = {}
sums = {}
for ch in chars:
    g = df.groupby(ch).agg(n=("y", "size"), k=("y", "sum"))
    sums[ch] = int(g["n"].sum())
    for lev, r in g.iterrows():
        n, k = int(r["n"]), int(r["k"])
        rate = k / n
        lo, hi = wilson(k, n)
        if n < min_n:
            v = "too small to judge"
        elif rate >= overall + thr and lo > overall:
            v = "high-risk"
        elif rate <= overall - thr and hi < overall:
            v = "low-risk"
        else:
            v = "not flagged"
        rev = float(df.loc[(df[ch] == lev) & (df["y"] == 1), "rev"].sum())
        segs[f"{ch} = {lev}"] = {"n": n, "cancellations": k, "rate": rate, "ci_low": lo, "ci_high": hi,
                                 "diff_pp": (rate - overall) * 100, "revenue_at_risk": rev, "verdict": v}

counts = pd.Series([s["verdict"] for s in segs.values()]).value_counts().to_dict()

# segments reported as high-risk / low-risk in report.md
report_high = {
    "special_requests_bin = 0": (70199, 0.478), "lead_time_bin = 181-365": (21533, 0.555),
    "deposit_type = Non Refund": (14586, 0.994), "market_segment = Groups": (19790, 0.611),
    "previous_cancellations_bin = 1": (6048, 0.944), "lead_time_bin = >365": (3147, 0.677),
    "meal = FB": (798, 0.599), "previous_cancellations_bin = 2+": (431, 0.529)}
report_low = {
    "previous_bookings_not_canceled_bin = 1": (1538, 0.051), "previous_bookings_not_canceled_bin = 2+": (2074, 0.058),
    "lead_time_bin = 0-7": (19632, 0.096), "customer_type = Group": (574, 0.101),
    "market_segment = Complementary": (728, 0.122), "is_repeated_guest = Yes": (3754, 0.147),
    "market_segment = Direct": (12581, 0.154), "distribution_channel = Direct": (14610, 0.175),
    "market_segment = Corporate": (5282, 0.188), "special_requests_bin = 2+": (15825, 0.212),
    "adr_bin = 0-50": (11830, 0.213), "special_requests_bin = 1": (33180, 0.220),
    "distribution_channel = Corporate": (6651, 0.221), "meal = Undefined": (1169, 0.245),
    "customer_type = Transient-Party": (25083, 0.254)}

comparison = []
for kind, rep in (("high-risk", report_high), ("low-risk", report_low)):
    for seg, (n_rep, r_rep) in rep.items():
        s = segs.get(seg)
        comparison.append({"segment": seg, "kind_report": kind, "n_report": n_rep, "n_critic": s["n"] if s else None,
                           "rate_report_1dp": r_rep, "rate_critic": s["rate"] if s else None,
                           "diff_pp_vs_rounded": (s["rate"] - r_rep) * 100 if s else None,
                           "verdict_critic": s["verdict"] if s else None})
flagged_critic = sorted(k for k, s in segs.items() if s["verdict"] in ("high-risk", "low-risk"))
flagged_report = sorted(list(report_high) + list(report_low))

# duplicates on mapped columns only (the pipeline used all 32 columns; this is an upper bound)
mapped_cols = list(col.keys())
dup_mapped = int(df.duplicated(subset=mapped_cols).sum())

# overlap checks for Part 4 (mapped columns only)
pc1 = df[df["previous_cancellations_bin"] == "1"]
nr = df[df["deposit_type"] == "Non Refund"]
long_lead = df[df["lead_time"] > 180]
overlap = {
    "prev_cancel_1_share_non_refund": float((pc1["deposit_type"] == "Non Refund").mean()),
    "prev_cancel_1_share_groups": float((pc1["market_segment"] == "Groups").mean()),
    "prev_cancel_1_excl_non_refund_n": int((pc1["deposit_type"] != "Non Refund").sum()),
    "prev_cancel_1_excl_non_refund_rate": float(pc1.loc[pc1["deposit_type"] != "Non Refund", "y"].mean()),
    "non_refund_share_lead_gt180": float((nr["lead_time"] > 180).mean()),
    "non_refund_share_customer_type_transient": float((nr["customer_type"] == "Transient").mean()),
    "non_refund_share_customer_type_group": float((nr["customer_type"] == "Group").mean()),
    "long_lead_share_non_refund": float((long_lead["deposit_type"] == "Non Refund").mean()),
    "groups_share_non_refund": float((df.loc[df["market_segment"] == "Groups", "deposit_type"] == "Non Refund").mean()),
    "adr_between_50_and_51_rows": int(((df["adr"] > 50) & (df["adr"] < 51)).sum()),
}

out = {
    "rows_loaded": int(len(pd.read_csv(src, usecols=[col["is_canceled"]]))),
    "raw_positive_rows": raw_positive,
    "filters": filters,
    "rows_analysed": N,
    "cancellations": C,
    "overall_rate": overall,
    "overall_ci": [olo, ohi],
    "revenue_at_risk": rev_at_risk,
    "segments_tested": len(segs),
    "verdict_counts": counts,
    "characteristic_sums": sums,
    "flagged_set_matches_report": flagged_critic == flagged_report,
    "flagged_only_critic": sorted(set(flagged_critic) - set(flagged_report)),
    "flagged_only_report": sorted(set(flagged_report) - set(flagged_critic)),
    "comparison": comparison,
    "segments": segs,
    "duplicates_on_mapped_columns": dup_mapped,
    "overlap": overlap,
}
json.dump(out, open(os.path.join(RUN, "critic_recompute.json"), "w"), indent=2)

print(f"segments tested {len(segs)}; verdict counts {counts}")
print("characteristic sums:", sums)
print("flagged set matches report:", out["flagged_set_matches_report"], out["flagged_only_critic"], out["flagged_only_report"])
for r in comparison:
    print(f"{r['segment']:<45} n rep {r['n_report']:>7,} crit {r['n_critic']:>7,} | rate rep {r['rate_report_1dp']:.3f} "
          f"crit {r['rate_critic']:.4f} diff {r['diff_pp_vs_rounded']:+.2f} pp | {r['verdict_critic']}")
for k in ["meal = FB", "special_requests_bin = 0", "deposit_type = Non Refund"]:
    s = segs[k]
    print(k, f"rev {s['revenue_at_risk']:,.2f} ci {s['ci_low']:.4f}-{s['ci_high']:.4f}")
print("duplicates on mapped columns:", dup_mapped)
print("overlap:", json.dumps(overlap, indent=1))
