"""Critic's independent recomputation for run smoke-20261205-2304.

Reads mapping.json and config.json from the run folder, then reads ONLY the mapped
columns of the source file. Applies the row filters described in report.md /
assumptions.md, computes the overall rate and every segment (bins as labelled in the
report), and writes critic_recompute.json next to this script.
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
src = ROOT / mapping["source_file"]

cols = {f: spec["column"] for f, spec in fields.items()}
usecols = sorted(set(cols.values()))
assert not set(usecols) & set(mapping.get("dropped_pii", [])), "PII column in usecols"
raw = pd.read_csv(src, usecols=usecols)
df = raw.rename(columns={v: k for k, v in cols.items()})
print(f"load: {len(df)} rows, {len(usecols)} mapped columns")

# 1. outcome coding
pos = fields["is_canceled"]["positive_values"]
pos_str = {str(p) for p in pos}
out_raw = df["is_canceled"]
outcome_missing = out_raw.isna()
df["y"] = out_raw.astype(str).isin(pos_str).astype(int)
# guard against float coding like "1.0"
df.loc[pd.to_numeric(out_raw, errors="coerce").isin([float(p) for p in pos if isinstance(p, (int, float))]), "y"] = 1
outcome_values = sorted(out_raw.dropna().astype(str).unique().tolist())
print(f"outcome values: {outcome_values}; positive: {pos}")

# 2. filters, each with a reason
log = []


def step(name, mask_drop, reason):
    global df
    before = len(df)
    df = df.loc[~mask_drop].copy()
    log.append({"step": name, "before": before, "after": len(df), "removed": before - len(df), "reason": reason})
    print(f"{name}: {before} -> {len(df)} (removed {before - len(df)}): {reason}")


step("outcome_missing", df["is_canceled"].isna(), "outcome missing")
party = ["adults", "children", "babies"]
step("party_missing", df[party].isna().any(axis=1), "missing adults/children/babies")
df["party_size"] = df[party].sum(axis=1)
step("party_zero", df["party_size"] <= 0, "party size 0")
step("adr_invalid", df["adr"].isna() | (df["adr"] < 0), "adr missing or negative")
step("adr_extreme", df["adr"] > config["adr_max"], f"adr > {config['adr_max']}")
step("lead_time_invalid", df["lead_time"].isna() | (df["lead_time"] < 0), "lead time missing or negative")

n = len(df)
k = int(df["y"].sum())
df["nights"] = df["weekend_nights"].fillna(0) + df["week_nights"].fillna(0)
df["revenue"] = df["adr"] * df["nights"]


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)


overall_rate = k / n
lo, hi = wilson(k, n)
rev_total = float(df.loc[df["y"] == 1, "revenue"].sum())
print(f"\nrows analysed {n}; cancellations {k}; rate {overall_rate:.4%}; CI {lo:.4%} to {hi:.4%}; revenue at risk {rev_total:,.2f}")


# 3. segment variables, binned as labelled in the report
def bin_num(x, edges, labels_fn):
    edges = list(edges)
    bins = [-np.inf] + edges[1:] + [np.inf]
    # right-closed: 0-7 = [0,7], 8-30 = (7,30], ..., >365 = (365, inf)
    labels = labels_fn(edges)
    return pd.cut(x, bins=bins, labels=labels, right=True).astype(str)


def range_labels(edges):
    labs = [f"{edges[0]}-{edges[1]}"]
    for a, b in zip(edges[1:-1], edges[2:]):
        labs.append(f"{a + 1}-{b}")
    labs.append(f">{edges[-1]}")
    return labs


def count_bin(x, top):
    x = x.astype(int)
    return np.where(x >= top, f"{top}+", x.astype(str))


def pool(s, min_n):
    s = s.fillna("Unknown").astype(str)
    vc = s.value_counts()
    rare = vc[vc < min_n].index
    return s.where(~s.isin(rare), "Other")


seg = pd.DataFrame(index=df.index)
seg["lead_time_bin"] = bin_num(df["lead_time"], config["lead_time_bins"], range_labels)
seg["adr_bin"] = bin_num(df["adr"], config["adr_bins"], range_labels)
seg["nights_bin"] = bin_num(df["nights"], config["nights_bins"], range_labels)
seg["party_size_bin"] = count_bin(df["party_size"], 4)
seg["previous_cancellations_bin"] = count_bin(df["previous_cancellations"], 2)
seg["previous_bookings_not_canceled_bin"] = count_bin(df["previous_bookings_not_canceled"], 2)
seg["special_requests_bin"] = count_bin(df["special_requests"], 2)
seg["is_repeated_guest"] = np.where(df["is_repeated_guest"].astype(int) == 1, "Yes", "No")
for c in ["hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type", "meal", "arrival_month"]:
    seg[c] = pool(df[c], config["rare_level_min_n"])

arrival_month_levels = seg["arrival_month"].value_counts().to_dict()
raw_month_counts = df["arrival_month"].value_counts().to_dict()
print(f"arrival_month raw level counts (max {max(raw_month_counts.values())}); pooled levels: {arrival_month_levels}")

thr = config["flag_threshold_pp"] / 100
min_n = config["min_n"]
rows = []
for c in seg.columns:
    if c == "arrival_month":
        continue
    for lvl, idx in seg.groupby(c).groups.items():
        sub = df.loc[idx]
        nn = len(sub)
        kk = int(sub["y"].sum())
        r = kk / nn
        l, h = wilson(kk, nn)
        if nn < min_n:
            v = "too small to judge"
        elif r >= overall_rate + thr and l > overall_rate:
            v = "high-risk"
        elif r <= overall_rate - thr and h < overall_rate:
            v = "low-risk"
        else:
            v = "not flagged"
        rows.append({
            "characteristic": c, "level": str(lvl), "n": nn, "cancellations": kk, "rate": r,
            "ci_low": l, "ci_high": h, "diff_pp": (r - overall_rate) * 100,
            "revenue_at_risk": float(sub.loc[sub["y"] == 1, "revenue"].sum()), "verdict": v,
        })
segs = pd.DataFrame(rows)
sums = segs.groupby("characteristic")["n"].sum().to_dict()
counts = segs["verdict"].value_counts().to_dict()

print("\nSegments (flagged first):")
order = {"high-risk": 0, "low-risk": 1, "not flagged": 2, "too small to judge": 3}
segs_sorted = segs.assign(o=segs["verdict"].map(order)).sort_values(["o", "characteristic", "level"]).drop(columns="o")
for _, r in segs_sorted.iterrows():
    print(f"  {r.characteristic} = {r.level}: n={r.n}, k={r.cancellations}, rate={r.rate:.4%}, "
          f"CI {r.ci_low:.4%}-{r.ci_high:.4%}, diff {r.diff_pp:+.2f} pp, rev {r.revenue_at_risk:,.2f}, {r.verdict}")
print(f"\nverdict counts: {counts}; segments: {len(segs)}")
print(f"segment sums per characteristic: {sums}")

# Duplicates among the mapped columns only (an upper bound on exact full-row duplicates)
dup_mapped = int(df[[c for c in cols.keys()]].duplicated().sum())
print(f"duplicate rows on mapped columns only (upper bound for full-row duplicates): {dup_mapped}")

# deposit composition check
dep = df.groupby(df["deposit_type"].astype(str)).agg(
    n=("y", "size"), rate=("y", "mean"), median_lead=("lead_time", "median"))
print("\ndeposit_type raw levels:\n", dep)

result = {
    "source_file": mapping["source_file"],
    "columns_read": usecols,
    "positive_values": pos,
    "outcome_values": outcome_values,
    "filters": log,
    "rows_analysed": n,
    "cancellations": k,
    "overall_rate": overall_rate,
    "overall_ci": [lo, hi],
    "revenue_at_risk_total": rev_total,
    "segments_tested": len(segs),
    "verdict_counts": counts,
    "segment_size_sums": {k_: int(v_) for k_, v_ in sums.items()},
    "arrival_month_pooled_levels": {str(k_): int(v_) for k_, v_ in arrival_month_levels.items()},
    "duplicates_on_mapped_columns": dup_mapped,
    "deposit_raw_levels": {str(i): {"n": int(r["n"]), "rate": float(r["rate"]), "median_lead": float(r["median_lead"])}
                           for i, r in dep.iterrows()},
    "flagged_segments": segs[segs["verdict"].isin(["high-risk", "low-risk"])].to_dict(orient="records"),
    "all_segments": segs.to_dict(orient="records"),
}
(RUN / "critic_recompute.json").write_text(json.dumps(result, indent=2, default=float))
print(f"\nwrote {RUN / 'critic_recompute.json'}")
