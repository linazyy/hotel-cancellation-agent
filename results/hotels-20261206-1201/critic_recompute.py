"""Critic's independent recomputation for run hotels-20261206-1201.

Reads only the columns mapped in mapping.json (no excluded or personal-data column),
codes the outcome from positive_values, applies the row filters described in the report
(Data used, Row filters) and assumptions.md, then recomputes the overall rate, revenue at
risk and every segment (bins as labelled in the report and config.json), plus a few
composition shares quoted in the report text. Writes critic_recompute.json next to this file.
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
usecols = sorted(set(col.values()))
assert not set(usecols) & set(mapping.get("dropped_pii", [])), "PII column mapped"
assert not set(usecols) & set(mapping.get("excluded_leakage", {})), "leakage column mapped"
assert not set(usecols) & set(mapping.get("excluded_post_booking", {})), "post-booking column mapped"

src = ROOT / mapping["source_file"]
raw = pd.read_csv(src, usecols=usecols)
df = raw.rename(columns={v: k for k, v in col.items()})
log = []


def step(name, mask_keep, reason):
    global df
    before = len(df)
    df = df[mask_keep].copy()
    log.append({"step": name, "before": before, "after": len(df), "removed": before - len(df), "reason": reason})
    print(f"{name}: {before} -> {len(df)} (removed {before - len(df)}): {reason}")


print(f"load: {len(df)} rows, {len(usecols)} mapped columns")
log.append({"step": "load", "before": len(df), "after": len(df), "removed": 0, "reason": "mapped columns only"})

# Outcome coding
pos = fields["is_canceled"]["positive_values"]
pos_str = {str(p) for p in pos}
step("outcome_missing", df["is_canceled"].notna(), "outcome missing")
df["y"] = df["is_canceled"].astype(str).str.strip().isin(pos_str).astype(int)
outcome_values = sorted(df["is_canceled"].astype(str).unique().tolist())

# Party
party = ["adults", "children", "babies"]
step("party_missing", df[party].notna().all(axis=1), "missing adults/children/babies")
df["party_size"] = df[party].sum(axis=1)
step("party_zero", df["party_size"] >= 1, "0 guests")
# adr
step("adr_invalid", df["adr"].notna() & (df["adr"] >= 0), "adr missing or negative")
step("adr_extreme", df["adr"] <= config["adr_max"], "adr above 5000")
# lead time
step("lead_time_invalid", df["lead_time"].notna() & (df["lead_time"] >= 0), "lead time missing or negative")

n = len(df)
k = int(df["y"].sum())


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


overall = k / n
olo, ohi = wilson(k, n)
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["revenue"] = df["adr"] * df["nights"]
rev_at_risk = float(df.loc[df["y"] == 1, "revenue"].sum())
print(f"overall: {k}/{n} = {overall:.4%} CI {olo:.4%}-{ohi:.4%}; revenue at risk {rev_at_risk:,.2f}")

# Bins (labels as in the report)
lt = df["lead_time"]
df["lead_time_bin"] = np.select(
    [lt <= 7, lt <= 30, lt <= 90, lt <= 180, lt <= 365],
    ["0-7", "8-30", "31-90", "91-180", "181-365"], ">365")
a = df["adr"]
df["adr_bin"] = np.select([a <= 50, a <= 100, a <= 150, a <= 200],
                          ["0-50", ">50-100", ">100-150", ">150-200"], ">200")
ni = df["nights"]
df["nights_bin"] = np.select([ni <= 2, ni <= 4, ni <= 7], ["0-2", "3-4", "5-7"], ">7")
ps = df["party_size"]
df["party_size_bin"] = np.select([ps == 1, ps == 2, ps == 3], ["1", "2", "3"], "4+")


def cnt3(s):
    return np.select([s == 0, s == 1], ["0", "1"], "2+")


df["previous_cancellations_bin"] = cnt3(df["previous_cancellations"])
df["previous_bookings_not_canceled_bin"] = cnt3(df["previous_bookings_not_canceled"])
df["special_requests_bin"] = cnt3(df["special_requests"])
df["is_repeated_guest"] = df["is_repeated_guest"].map({1: "Yes", 0: "No"}).fillna("Unknown")

cats = ["hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type", "meal", "arrival_month"]
for c in cats:
    s = df[c].fillna("Unknown").astype(str)
    vc = s.value_counts()
    rare = vc[vc < config["rare_level_min_n"]].index
    df[c] = s.where(~s.isin(rare), "Other")

chars = ["hotel", "lead_time_bin", "deposit_type", "market_segment", "distribution_channel", "customer_type",
         "is_repeated_guest", "previous_cancellations_bin", "previous_bookings_not_canceled_bin", "meal",
         "special_requests_bin", "arrival_month", "adr_bin", "nights_bin", "party_size_bin"]


def verdict(rate, lo, hi, nn, ov):
    if nn < config["min_n"]:
        return "too small to judge"
    if (rate - ov) * 100 >= config["flag_threshold_pp"] and lo > ov:
        return "high-risk"
    if (ov - rate) * 100 >= config["flag_threshold_pp"] and hi < ov:
        return "low-risk"
    return "not flagged"


def segments(d):
    ov = d["y"].mean()
    rows = []
    for c in chars:
        for lev, g in d.groupby(c):
            nn = len(g)
            kk = int(g["y"].sum())
            r = kk / nn
            lo, hi = wilson(kk, nn)
            rows.append({"characteristic": c, "level": str(lev), "n": nn, "cancellations": kk, "rate": r,
                         "ci_low": lo, "ci_high": hi, "diff_pp": (r - ov) * 100,
                         "revenue_at_risk": float(g.loc[g["y"] == 1, "revenue"].sum()),
                         "verdict": verdict(r, lo, hi, nn, ov)})
    return rows


seg = segments(df)
sizes = {}
for c in chars:
    sizes[c] = int(sum(r["n"] for r in seg if r["characteristic"] == c))
counts = pd.Series([r["verdict"] for r in seg]).value_counts().to_dict()
print(f"segments: {len(seg)}; verdicts {counts}")
print("segment sizes sum to rows analysed:", all(v == n for v in sizes.values()))
for r in sorted(seg, key=lambda r: (r["verdict"], -r["revenue_at_risk"])):
    if r["verdict"] in ("high-risk", "low-risk"):
        print(f"  {r['verdict']:9s} {r['characteristic']} = {r['level']}: n={r['n']} rate={r['rate']:.2%} "
              f"CI {r['ci_low']:.2%}-{r['ci_high']:.2%} diff={r['diff_pp']:+.1f} rev={r['revenue_at_risk']:,.0f}")

# Composition shares quoted in the report text
def share(mask_a, mask_b):
    return float((mask_a & mask_b).sum() / mask_a.sum())


NR = df["deposit_type"] == "Non Refund"
GR = df["market_segment"] == "Groups"
TA = df["distribution_channel"] == "TA/TO"
LT365 = df["lead_time_bin"] == ">365"
LT181 = df["lead_time_bin"] == "181-365"
PC1 = df["previous_cancellations_bin"] == "1"
SR0 = df["special_requests_bin"] == "0"
comp = {
    "groups_and_TA_TO_share_of_non_refund": share(NR, GR & TA),
    "groups_share_of_non_refund": share(NR, GR),
    "groups_and_TA_TO_share_of_lead_gt365": share(LT365, GR & TA),
    "groups_share_of_lead_gt365": share(LT365, GR),
    "groups_and_TA_TO_share_of_prev_canc_1": share(PC1, GR & TA),
    "groups_share_of_prev_canc_1": share(PC1, GR),
    "non_refund_share_of_special_requests_0": share(SR0, NR),
    "groups_share_of_special_requests_0": share(SR0, GR),
    "no_deposit_share_of_special_requests_0": share(SR0, df["deposit_type"] == "No Deposit"),
    "groups_share_of_lead_181_365": share(LT181, GR),
    "non_refund_share_of_lead_181_365": share(LT181, NR),
    "median_lead_non_refund": float(df.loc[NR, "lead_time"].median()),
    "median_lead_no_deposit": float(df.loc[df["deposit_type"] == "No Deposit", "lead_time"].median()),
}
print("composition:", json.dumps(comp, indent=1))

# Duplicates on the mapped (analysed) columns only, and the run without them
dup_mask = df.duplicated(subset=list(col), keep="first")
n_dup_mapped = int(dup_mask.sum())
d2 = df[~dup_mask].copy()
seg2 = segments(d2)
ov2 = float(d2["y"].mean())
print(f"duplicates on mapped columns: {n_dup_mapped}; without them n={len(d2)}, rate={ov2:.4%}")
watch = {("special_requests_bin", "0"), ("special_requests_bin", "1"), ("special_requests_bin", "2+"),
         ("lead_time_bin", "181-365"), ("lead_time_bin", ">365"), ("deposit_type", "Non Refund"),
         ("previous_cancellations_bin", "1"), ("previous_cancellations_bin", "2+"), ("market_segment", "Groups")}
seg2_watch = [r for r in seg2 if (r["characteristic"], r["level"]) in watch]
for r in seg2_watch:
    print(f"  no-dup(mapped) {r['characteristic']} = {r['level']}: n={r['n']} rate={r['rate']:.2%} -> {r['verdict']}")

out = {
    "source_file": mapping["source_file"],
    "columns_read": usecols,
    "outcome_values": outcome_values,
    "positive_values": pos,
    "filters": log,
    "rows_analysed": n,
    "cancellations": k,
    "overall_rate": overall,
    "overall_ci": [olo, ohi],
    "revenue_at_risk": rev_at_risk,
    "segments_tested": len(seg),
    "verdict_counts": counts,
    "segment_sizes_by_characteristic": sizes,
    "segments": seg,
    "composition": comp,
    "duplicates_on_mapped_columns": n_dup_mapped,
    "without_mapped_duplicates": {"rows": len(d2), "overall_rate": ov2, "watched_segments": seg2_watch},
}
(RUN / "critic_recompute.json").write_text(json.dumps(out, indent=2, default=float))
print("wrote", RUN / "critic_recompute.json")
