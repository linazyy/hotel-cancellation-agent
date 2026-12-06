"""Critic's independent recomputation for run smoke-20261206-1152.

Reads only RUN/mapping.json, RUN/config.json and the mapped columns of the source file.
Does not import any pipeline code. Writes RUN/critic_recompute.json.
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

fields = {k: v["column"] for k, v in mapping["fields"].items()}
cols = sorted(set(fields.values()))
assert not set(cols) & set(mapping["dropped_pii"]), "a PII column is mapped"

# Header only (no values) to check that every column is accounted for in mapping.json.
header = list(pd.read_csv(src, nrows=0).columns)
accounted = (set(cols) | set(mapping["dropped_pii"]) | set(mapping["excluded_leakage"])
             | set(mapping["excluded_post_booking"]) | set(mapping["unmapped"]))
unaccounted = [c for c in header if c not in accounted]

df = pd.read_csv(src, usecols=cols)
df = df.rename(columns={v: k for k, v in fields.items()})
log = []


def step(name, mask_keep, reason):
    global df
    before = len(df)
    df = df[mask_keep].copy()
    log.append({"step": name, "before": before, "after": len(df), "removed": before - len(df), "reason": reason})
    print(f"{name}: {before} -> {len(df)} (removed {before - len(df)}): {reason}")


print(f"loaded {len(df)} rows, {len(cols)} mapped columns")
# Duplicates on the analysed (mapped) columns, before any filter
dup_analysed_raw = int(df.duplicated().sum())

pos = set(str(v) for v in mapping["fields"]["is_canceled"]["positive_values"])
outcome_values = sorted(df["is_canceled"].dropna().astype(str).unique().tolist())

step("outcome_missing", df["is_canceled"].notna(), "outcome missing")
df["y"] = df["is_canceled"].astype(str).isin(pos).astype(int)
party_cols = ["adults", "children", "babies"]
step("party_missing", df[party_cols].notna().all(axis=1), "missing adults/children/babies")
df["party_size"] = df[party_cols].sum(axis=1)
step("party_zero", df["party_size"] >= 1, "0 guests")
step("adr_invalid", df["adr"].notna() & (df["adr"] >= 0), "adr missing or negative")
step("adr_extreme", df["adr"] <= config["adr_max"], "adr > 5000")
step("lead_time_invalid", df["lead_time"].notna() & (df["lead_time"] >= 0), "lead time missing or negative")

N = len(df)
dup_analysed_after = int(df.drop(columns=["y", "party_size"]).duplicated().sum())
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["revenue"] = df["adr"] * df["nights"]


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


k = int(df["y"].sum())
overall = k / N
lo, hi = wilson(k, N)
rev_total = float(df.loc[df["y"] == 1, "revenue"].sum())
print(f"rows {N}, cancellations {k}, rate {overall:.4f}, CI {lo:.4f}-{hi:.4f}, revenue at risk {rev_total:.2f}")


# Bins (labels as in the report)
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


df["lead_time_bin"] = df["lead_time"].map(lead_bin)
df["adr_bin"] = df["adr"].map(adr_bin)
df["nights_bin"] = df["nights"].map(nights_bin)
df["party_size_bin"] = df["party_size"].map(lambda x: "4+" if x >= 4 else str(int(x)))
df["previous_cancellations_bin"] = df["previous_cancellations"].map(count_bin)
df["previous_bookings_not_canceled_bin"] = df["previous_bookings_not_canceled"].map(count_bin)
df["special_requests_bin"] = df["special_requests"].map(count_bin)

cats = ["hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type", "meal", "arrival_month"]
raw_levels = {}
for c in cats:
    s = df[c].astype(object).where(df[c].notna(), "Unknown").astype(str)
    if c == "is_repeated_guest":
        pass
    vc = s.value_counts()
    raw_levels[c] = {str(a): int(b) for a, b in vc.items()}
    rare = vc[vc < config["rare_level_min_n"]].index
    df[c + "_seg"] = s.where(~s.isin(rare), "Other")
df["is_repeated_guest_seg"] = df["is_repeated_guest"].map(lambda v: "Yes" if v == 1 else "No")

seg_chars = {
    "hotel": "hotel_seg", "deposit_type": "deposit_type_seg", "market_segment": "market_segment_seg",
    "distribution_channel": "distribution_channel_seg", "customer_type": "customer_type_seg",
    "meal": "meal_seg", "arrival_month": "arrival_month_seg", "is_repeated_guest": "is_repeated_guest_seg",
    "lead_time_bin": "lead_time_bin", "adr_bin": "adr_bin", "nights_bin": "nights_bin",
    "party_size_bin": "party_size_bin", "previous_cancellations_bin": "previous_cancellations_bin",
    "previous_bookings_not_canceled_bin": "previous_bookings_not_canceled_bin",
    "special_requests_bin": "special_requests_bin",
}

segments = []
sums = {}
for name, col in seg_chars.items():
    g = df.groupby(col)
    sums[name] = int(g.size().sum())
    n_levels = g.ngroups
    for level, sub in g:
        n = len(sub)
        kk = int(sub["y"].sum())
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
        segments.append({
            "characteristic": name, "level": str(level), "n": n, "cancellations": kk, "rate": r,
            "ci_low": l, "ci_high": h, "diff_pp": diff, "verdict": verdict, "single_level": n_levels == 1,
            "revenue_at_risk": float(sub.loc[sub["y"] == 1, "revenue"].sum()),
        })

seg_df = pd.DataFrame(segments)
tested = seg_df[~seg_df["single_level"]]
counts = tested["verdict"].value_counts().to_dict()

# Deposit composition (by raw deposit level)
dep = []
for level, sub in df.groupby(df["deposit_type"].astype(str)):
    dep.append({
        "deposit_type": level, "n": len(sub), "rate": float(sub["y"].mean()),
        "median_lead_time": float(sub["lead_time"].median()),
        "share_online_ta": float((sub["market_segment"] == "Online TA").mean()),
        "share_ta_to": float((sub["distribution_channel"] == "TA/TO").mean()),
        "share_transient": float((sub["customer_type"] == "Transient").mean()),
        "top_market_segment_raw": sub["market_segment"].value_counts().to_dict(),
    })

leak_suspects = seg_df[((seg_df["rate"] == 0) | (seg_df["rate"] == 1)) & (seg_df["n"] >= 400)]
extreme_small = seg_df[((seg_df["rate"] == 0) | (seg_df["rate"] == 1))][["characteristic", "level", "n", "rate"]]

out = {
    "source_file": mapping["source_file"],
    "columns_read": cols,
    "header_columns": len(header),
    "header_unaccounted_in_mapping": unaccounted,
    "outcome_values": outcome_values,
    "positive_values": sorted(pos),
    "filters": log,
    "rows_analysed": N,
    "cancellations": k,
    "overall_rate": overall,
    "overall_ci": [lo, hi],
    "revenue_at_risk_total": rev_total,
    "duplicates_on_mapped_columns_raw_file": dup_analysed_raw,
    "duplicates_on_mapped_columns_after_filters": dup_analysed_after,
    "segment_size_sums": sums,
    "segments_tested_excluding_single_level": int(len(tested)),
    "verdict_counts": counts,
    "flagged": seg_df[seg_df["verdict"].isin(["high-risk", "low-risk"])].to_dict(orient="records"),
    "all_segments": seg_df.to_dict(orient="records"),
    "arrival_month_raw_levels": raw_levels["arrival_month"],
    "deposit_type_raw_levels": raw_levels["deposit_type"],
    "market_segment_raw_levels": raw_levels["market_segment"],
    "deposit_composition": dep,
    "leakage_suspects_ge400": leak_suspects[["characteristic", "level", "n", "rate"]].to_dict(orient="records"),
    "extreme_rate_segments_any_n": extreme_small.to_dict(orient="records"),
}
(RUN / "critic_recompute.json").write_text(json.dumps(out, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))

print("segment size sums:", sums)
print("tested:", len(tested), "verdicts:", counts)
for r in out["flagged"]:
    print("FLAG", r["characteristic"], r["level"], r["n"], f"{r['rate']:.4f}", f"{r['ci_low']:.4f}-{r['ci_high']:.4f}",
          f"{r['diff_pp']:.2f}pp", f"{r['revenue_at_risk']:.2f}", r["verdict"])
print("arrival_month raw levels:", raw_levels["arrival_month"])
print("deposit raw levels:", raw_levels["deposit_type"])
print("market segment raw levels:", raw_levels["market_segment"])
for d in dep:
    print("DEP", d)
print("leak suspects (n>=400, 0%/100%):", out["leakage_suspects_ge400"])
print("extreme rates any n:", out["extreme_rate_segments_any_n"])
print("dups on mapped cols (raw / after filters):", dup_analysed_raw, dup_analysed_after)
print("header columns:", len(header), "unaccounted:", unaccounted)
