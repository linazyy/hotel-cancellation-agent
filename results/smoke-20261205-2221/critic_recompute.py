"""Critic's independent recomputation for run smoke-20261205-2221.

Reads only RUN/mapping.json, the source file (mapped columns only), and RUN's own
output files (for consistency checks). Writes RUN/critic_recompute.json.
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
pii = set(mapping.get("dropped_pii", []))

cols = {std: spec["column"] for std, spec in fields.items()}
usecols = sorted(set(cols.values()))
assert not (set(usecols) & pii), "a mapped column is listed as personal data"

src = ROOT / mapping["source_file"]
raw = pd.read_csv(src, usecols=usecols)
df = raw.rename(columns={v: k for k, v in cols.items()})
out = {"rows_loaded": int(len(df))}
print("loaded", len(df), "rows,", len(usecols), "mapped columns")

# 1. outcome
pos = fields["is_canceled"]["positive_values"]
pos_str = {str(p) for p in pos}
outcome_raw = df["is_canceled"]
out["outcome_distinct_values"] = sorted(outcome_raw.dropna().astype(str).unique().tolist())
df["y"] = outcome_raw.astype(str).isin(pos_str).astype(int)
df.loc[outcome_raw.isna(), "y"] = np.nan
out["positive_rows_raw"] = int((df["y"] == 1).sum())

# 2. filters, by reason
filters = []


def apply(mask_drop, reason):
    global df
    before = len(df)
    df = df.loc[~mask_drop].copy()
    filters.append({"reason": reason, "before": before, "after": len(df), "removed": before - len(df)})
    print(f"filter {reason}: {before} -> {len(df)} (removed {before - len(df)})")


apply(df["y"].isna(), "outcome missing")
party = ["adults", "children", "babies"]
apply(df[party].isna().any(axis=1), "party size missing")
apply(df[party].sum(axis=1) < 1, "party size 0")
apply(df["adr"].isna() | (df["adr"] < 0), "adr missing or negative")
apply(df["adr"] > config["adr_max"], "adr above cut-off")
apply(df["lead_time"].isna() | (df["lead_time"] < 0), "lead time missing or negative")
out["filters"] = filters
out["rows_analysed"] = int(len(df))

# 3. overall


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


df["nights"] = df["weekend_nights"] + df["week_nights"]
df["party_size"] = df[party].sum(axis=1)
df["revenue"] = df["adr"] * df["nights"]
n = len(df)
k = int(df["y"].sum())
lo, hi = wilson(k, n)
overall = k / n
out["overall"] = {
    "n": n, "cancellations": k, "rate": overall, "ci_low": lo, "ci_high": hi,
    "revenue_at_risk": float(df.loc[df["y"] == 1, "revenue"].sum()),
}
print("overall", out["overall"])

# duplicates among mapped columns only (a lower bound on distinctness; full-row
# duplicates need columns I am not allowed to read)
dup_mapped = int(raw.duplicated().sum())
out["duplicate_rows_on_mapped_columns_raw_file"] = dup_mapped

# 4. segments


def label_bins(x, edges, last_label_fmt=">{}"):
    labels, prev = [], None
    for i, e in enumerate(edges):
        if i == 0:
            continue
        a = edges[i - 1] if i == 1 else edges[i - 1] + 1
        labels.append(f"{a}-{e}")
    labels.append(f">{edges[-1]}")
    bins = [-np.inf] + list(edges[1:]) + [np.inf]
    return pd.cut(x, bins=bins, labels=labels, right=True).astype(str)


def count_bin(x, top):
    return x.clip(upper=top).astype(int).astype(str).replace({str(top): f"{top}+"})


seg = pd.DataFrame(index=df.index)
seg["lead_time_bin"] = label_bins(df["lead_time"], config["lead_time_bins"])
seg["adr_bin"] = label_bins(df["adr"], config["adr_bins"])
seg["nights_bin"] = label_bins(df["nights"], config["nights_bins"])
seg["party_size_bin"] = count_bin(df["party_size"], 4)
seg["previous_cancellations_bin"] = count_bin(df["previous_cancellations"], 2)
seg["previous_bookings_not_canceled_bin"] = count_bin(df["previous_bookings_not_canceled"], 2)
seg["special_requests_bin"] = count_bin(df["special_requests"], 2)
seg["is_repeated_guest"] = df["is_repeated_guest"].map({1: "Yes", 0: "No"}).fillna("Unknown")

raw_levels = {}
for c in ["hotel", "deposit_type", "market_segment", "distribution_channel",
          "customer_type", "meal", "arrival_month"]:
    s = df[c].astype("object").where(df[c].notna(), "Unknown").astype(str)
    vc = s.value_counts()
    raw_levels[c] = {str(a): int(b) for a, b in vc.items()}
    rare = vc[vc < config["rare_level_min_n"]].index
    seg[c] = s.where(~s.isin(rare), "Other")
out["raw_level_counts_before_pooling"] = raw_levels

rows = []
for c in seg.columns:
    for lvl, idx in seg.groupby(seg[c]).groups.items():
        sub = df.loc[idx]
        nn, kk = len(sub), int(sub["y"].sum())
        l, h = wilson(kk, nn)
        r = kk / nn
        diff = (r - overall) * 100
        if nn < config["min_n"]:
            v = "too small to judge"
        elif diff >= config["flag_threshold_pp"] and l > overall:
            v = "high-risk"
        elif diff <= -config["flag_threshold_pp"] and h < overall:
            v = "low-risk"
        else:
            v = "not flagged"
        rows.append({"characteristic": c, "level": str(lvl), "n": nn, "cancellations": kk,
                     "rate": r, "ci_low": l, "ci_high": h, "diff_pp": diff,
                     "revenue_at_risk": float(sub.loc[sub["y"] == 1, "revenue"].sum()),
                     "verdict": v})
segs = pd.DataFrame(rows)
out["segments"] = rows
out["segment_size_sums"] = {c: int(segs.loc[segs.characteristic == c, "n"].sum())
                            for c in segs.characteristic.unique()}
out["verdict_counts"] = segs["verdict"].value_counts().to_dict()
print(segs.sort_values("diff_pp").to_string(index=False))
print("verdict counts", out["verdict_counts"])

# 5. compare with the pipeline's segments.csv (consistency only, not reused)
pipe = pd.read_csv(RUN / "segments.csv")
m = pipe.merge(segs, on=["characteristic", "level"], how="outer", suffixes=("_pipe", "_critic"),
               indicator=True)
cmp = []
for _, r in m.iterrows():
    cmp.append({
        "segment": f"{r.characteristic} = {r.level}",
        "in": r["_merge"],
        "n_pipe": None if pd.isna(r.get("n_pipe")) else int(r["n_pipe"]),
        "n_critic": None if pd.isna(r.get("n_critic")) else int(r["n_critic"]),
        "rate_diff_pp": None if pd.isna(r.get("rate_pipe")) or pd.isna(r.get("rate_critic"))
        else (r["rate_pipe"] - r["rate_critic"]) * 100,
        "verdict_pipe": r.get("verdict_pipe"), "verdict_critic": r.get("verdict_critic"),
        "rate_inside_own_ci": None if pd.isna(r.get("rate_pipe"))
        else bool(r["ci_low_pipe"] - 1e-12 <= r["rate_pipe"] <= r["ci_high_pipe"] + 1e-12),
    })
out["comparison_with_segments_csv"] = cmp
bad = [c for c in cmp if c["in"] != "both" or c["n_pipe"] != c["n_critic"]
       or abs(c["rate_diff_pp"] or 0) > 0.1 or c["verdict_pipe"] != c["verdict_critic"]
       or c["rate_inside_own_ci"] is False]
out["mismatches_with_segments_csv"] = bad
print("mismatches with segments.csv:", bad if bad else "none")

# 6. duplicate-free robustness (on mapped columns only; see note above)
d = df.loc[~raw.loc[df.index].duplicated()]
out["dedup_on_mapped_columns"] = {"rows": int(len(d)), "cancellations": int(d["y"].sum()),
                                  "rate": float(d["y"].mean())}
nd = d.loc[seg.loc[d.index, "deposit_type"] == "No Deposit"]
out["dedup_on_mapped_columns"]["no_deposit_rate"] = float(nd["y"].mean())
out["dedup_on_mapped_columns"]["no_deposit_diff_pp"] = float((nd["y"].mean() - d["y"].mean()) * 100)
print("dedup (mapped columns)", out["dedup_on_mapped_columns"])

# 7. deposit composition spot check
grp = seg["deposit_type"]
out["deposit_median_lead_time"] = df.groupby(grp)["lead_time"].median().to_dict()
out["deposit_market_segment_share"] = (pd.crosstab(grp, seg["market_segment"], normalize="index")
                                       .round(4).to_dict(orient="index"))
out["deposit_channel_share"] = (pd.crosstab(grp, seg["distribution_channel"], normalize="index")
                                .round(4).to_dict(orient="index"))
print("deposit medians", out["deposit_median_lead_time"])
print("deposit x market segment", out["deposit_market_segment_share"])
print("deposit x channel", out["deposit_channel_share"])
print("raw levels", raw_levels)

(RUN / "critic_recompute.json").write_text(json.dumps(out, indent=2, default=str))
print("wrote", RUN / "critic_recompute.json")
