"""Critic's independent recomputation for run V3_leak_stay-20261206-1519.

Reads only the columns mapped in mapping.json "fields", codes the outcome, applies the row
filters described in report.md / assumptions.md, and recomputes the overall rate and every
high-risk and low-risk segment in the report. Writes critic_recompute.json next to this file.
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
fields = mapping["fields"]
col = {k: v["column"] for k, v in fields.items()}
usecols = sorted(set(col.values()))
assert not (set(usecols) & set(mapping.get("dropped_pii", []))), "PII column in fields"

src = ROOT / mapping["source_file"]
df = pd.read_csv(src, usecols=usecols)
df = df.rename(columns={v: k for k, v in col.items()})
log = [("load", len(df), "mapped columns only")]
print(f"load: {len(df)} rows")

# Outcome coding
pos = fields["is_canceled"]["positive_values"]
pos_str = {str(p) for p in pos}


def step(name, mask_drop, reason):
    global df
    before = len(df)
    df = df[~mask_drop].copy()
    log.append((name, before, before - len(df), reason))
    print(f"{name}: {before} -> {len(df)} (removed {before - len(df)}): {reason}")


step("outcome_missing", df["is_canceled"].isna(), "outcome missing")
df["y"] = df["is_canceled"].astype(str).str.strip().isin(pos_str) | df["is_canceled"].isin(pos)
df["y"] = df["y"].astype(int)
party = ["adults", "children", "babies"]
step("party_missing", df[party].isna().any(axis=1), "missing adults/children/babies")
step("party_zero", df[party].sum(axis=1) == 0, "0 guests")
step("adr_invalid", df["adr"].isna() | (df["adr"] < 0), "adr missing or negative")
step("adr_extreme", df["adr"] > config["adr_max"], "adr above 5000")
step("lead_time_invalid", df["lead_time"].isna() | (df["lead_time"] < 0), "lead time missing or negative")

N = len(df)
K = int(df["y"].sum())
p = K / N


def wilson(k, n, z=1.959963984540054):
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


lo, hi = wilson(K, N)
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["rev"] = df["adr"] * df["nights"]
rev_total = float(df.loc[df["y"] == 1, "rev"].sum())
print(f"rows {N}, cancelled {K}, rate {p:.4%}, CI {lo:.4%}-{hi:.4%}, revenue at risk {rev_total:,.2f}")

# Bins (labels as in the report; right-closed edges from config.json)
lt = config["lead_time_bins"]  # 0,7,30,90,180,365
def lt_bin(x):
    if x <= lt[1]:
        return "0-7"
    for a, b in zip(lt[1:-1], lt[2:]):
        if x <= b:
            return f"{a + 1}-{b}"
    return ">365"

ab = config["adr_bins"]  # 0,50,100,150,200
def adr_bin(x):
    if x <= ab[1]:
        return "0-50"
    for a, b in zip(ab[1:-1], ab[2:]):
        if x <= b:
            return f">{a}-{b}"
    return ">200"

def cnt_bin(x):
    return "0" if x == 0 else ("1" if x == 1 else "2+")

df["lead_time_bin"] = df["lead_time"].map(lt_bin)
df["adr_bin"] = df["adr"].map(adr_bin)
df["special_requests_bin"] = df["special_requests"].map(cnt_bin)
df["previous_cancellations_bin"] = df["previous_cancellations"].map(cnt_bin)
df["previous_bookings_not_canceled_bin"] = df["previous_bookings_not_canceled"].map(cnt_bin)
df["is_repeated_guest"] = df["is_repeated_guest"].map(lambda v: "Yes" if str(v).strip() in {"1", "1.0", "Yes", "yes", "True"} else "No")
for c in ["deposit_type", "market_segment", "distribution_channel", "customer_type", "meal", "hotel", "arrival_month"]:
    df[c] = df[c].fillna("Unknown").astype(str)
    vc = df[c].value_counts()
    rare = vc[vc < config["rare_level_min_n"]].index
    df[c] = df[c].where(~df[c].isin(rare), "Other")

targets = [
    ("special_requests_bin", "0"), ("lead_time_bin", "181-365"), ("deposit_type", "Non Refund"),
    ("market_segment", "Groups"), ("previous_cancellations_bin", "1"), ("lead_time_bin", ">365"),
    ("lead_time_bin", "0-7"), ("is_repeated_guest", "Yes"), ("market_segment", "Direct"),
    ("distribution_channel", "Direct"), ("market_segment", "Corporate"), ("adr_bin", "0-50"),
    ("special_requests_bin", "2+"), ("special_requests_bin", "1"),
    ("distribution_channel", "Corporate"), ("customer_type", "Transient-Party"),
]


def verdict(k, n):
    r = k / n
    l, h = wilson(k, n)
    if n < config["min_n"]:
        return "too small to judge"
    if r >= p + config["flag_threshold_pp"] / 100 and l > p:
        return "high-risk"
    if r <= p - config["flag_threshold_pp"] / 100 and h < p:
        return "low-risk"
    return "not flagged"


segs = {}
for c, lvl in targets:
    m = df[c] == lvl
    n = int(m.sum()); k = int(df.loc[m, "y"].sum())
    l, h = wilson(k, n)
    segs[f"{c} = {lvl}"] = {
        "n": n, "cancellations": k, "rate": k / n, "ci_low": l, "ci_high": h,
        "diff_pp": (k / n - p) * 100,
        "revenue_at_risk": float(df.loc[m & (df["y"] == 1), "rev"].sum()),
        "verdict": verdict(k, n),
    }
    print(f"{c} = {lvl}: n {n}, rate {k/n:.4%}, CI {l:.4%}-{h:.4%}, rev {segs[f'{c} = {lvl}']['revenue_at_risk']:,.2f}, {segs[f'{c} = {lvl}']['verdict']}")

# Full segment scan: verdict counts, sizes per characteristic, leakage suspects (0% or 100%, n >= 400)
chars = ["hotel", "lead_time_bin", "deposit_type", "market_segment", "distribution_channel", "customer_type",
         "is_repeated_guest", "previous_cancellations_bin", "previous_bookings_not_canceled_bin", "meal",
         "special_requests_bin", "arrival_month", "adr_bin"]
df["nights_bin"] = pd.cut(df["nights"], bins=[-1, 2, 4, 7, np.inf], labels=["0-2", "3-4", "5-7", ">7"]).astype(str)
psize = df[party].sum(axis=1)
df["party_size_bin"] = psize.map(lambda s: "4+" if s >= 4 else str(int(s)))
chars += ["nights_bin", "party_size_bin"]
counts = {"high-risk": 0, "low-risk": 0, "not flagged": 0, "too small to judge": 0}
sizes = {}
leak = []
nseg = 0
for c in chars:
    g = df.groupby(c)["y"].agg(["size", "sum"])
    sizes[c] = int(g["size"].sum())
    for lvl, row in g.iterrows():
        nseg += 1
        v = verdict(int(row["sum"]), int(row["size"]))
        counts[v] += 1
        r = row["sum"] / row["size"]
        if row["size"] >= 400 and (r == 0 or r == 1):
            leak.append(f"{c} = {lvl}")
print("segments", nseg, counts)
print("sizes per characteristic", sizes)
print("leakage suspects (0%/100%, n>=400):", leak)

# Duplicates on analysed (mapped) columns among cleaned rows
dup_analysed = int(df[[k for k in col.keys()]].duplicated().sum())
print("duplicate rows on analysed columns:", dup_analysed)

out = {
    "filters": [list(x) for x in log],
    "rows_analysed": N, "cancellations": K, "overall_rate": p, "overall_ci": [lo, hi],
    "revenue_at_risk_total": rev_total,
    "segments_tested": nseg, "verdict_counts": counts,
    "sizes_per_characteristic": sizes, "leakage_suspects": leak,
    "duplicate_rows_on_analysed_columns": dup_analysed,
    "segments": segs,
}
(RUN / "critic_recompute.json").write_text(json.dumps(out, indent=2))
print("wrote", RUN / "critic_recompute.json")
