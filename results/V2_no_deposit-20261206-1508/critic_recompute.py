"""Critic's independent recomputation for this run.

Reads mapping.json and config.json from this folder, then only the mapped columns
of the source file. Applies the row filters described in report.md / assumptions.md,
recomputes the overall rate and every high-risk / low-risk segment named in the
report, and writes critic_recompute.json next to this script.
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
assert not set(col.values()) & set(mapping.get("dropped_pii", [])), "mapped column is PII"

src = ROOT / mapping["source_file"]
df = pd.read_csv(src, usecols=sorted(set(col.values())))
df = df.rename(columns={v: k for k, v in col.items()})
log = []


def step(name, mask_keep, reason):
    global df
    before = len(df)
    df = df[mask_keep].copy()
    log.append({"step": name, "before": before, "after": len(df), "removed": before - len(df), "reason": reason})
    print(f"{name}: {before} -> {len(df)} (removed {before - len(df)}): {reason}")


print(f"load: {len(df)} rows, {df.shape[1]} mapped columns")
log.append({"step": "load", "before": len(df), "after": len(df), "removed": 0, "reason": "mapped columns only"})

pos = fields["is_canceled"]["positive_values"]
step("outcome_missing", df["is_canceled"].notna(), "outcome missing")
df["y"] = df["is_canceled"].isin(pos) | df["is_canceled"].astype(str).isin([str(p) for p in pos])
df["y"] = df["y"].astype(int)

party = ["adults", "children", "babies"]
step("party_missing", df[party].notna().all(axis=1), "missing adults/children/babies")
df["party"] = df[party].sum(axis=1)
step("party_zero", df["party"] > 0, "0 guests")
step("adr_invalid", df["adr"].notna() & (df["adr"] >= 0), "adr missing or negative")
step("adr_extreme", df["adr"] <= config["adr_max"], f"adr above {config['adr_max']}")
step("lead_time_invalid", df["lead_time"].notna() & (df["lead_time"] >= 0), "lead time missing or negative")

N = len(df)
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["rev"] = df["adr"] * df["nights"]


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


# --- bins (own code, from config.json and the labels in the report) ---
lt = df["lead_time"]
df["lead_time_bin"] = np.select(
    [lt <= 7, lt <= 30, lt <= 90, lt <= 180, lt <= 365],
    ["0-7", "8-30", "31-90", "91-180", "181-365"], default=">365")
a = df["adr"]
df["adr_bin"] = np.select([a <= 50, a <= 100, a <= 150, a <= 200],
                          ["0-50", ">50-100", ">100-150", ">150-200"], default=">200")
sr = df["special_requests"]
df["special_requests_bin"] = np.where(sr == 0, "0", np.where(sr == 1, "1", "2+"))
pc = df["previous_cancellations"]
df["previous_cancellations_bin"] = np.where(pc == 0, "0", np.where(pc == 1, "1", "2+"))
df["is_repeated_guest_lbl"] = np.where(df["is_repeated_guest"] == 1, "Yes", "No")


def pooled(s, min_n=config["rare_level_min_n"]):
    s = s.fillna("Unknown").astype(str)
    vc = s.value_counts()
    rare = vc[vc < min_n].index
    return s.where(~s.isin(rare), "Other")


for c in ["market_segment", "distribution_channel", "customer_type", "meal", "hotel"]:
    df[c + "_p"] = pooled(df[c])

k_all = int(df["y"].sum())
rate_all = k_all / N
lo, hi = wilson(k_all, N)
rev_all = float(df.loc[df["y"] == 1, "rev"].sum())

segments = {
    # high-risk in report
    "special_requests_bin = 0": df["special_requests_bin"] == "0",
    "lead_time_bin = 181-365": df["lead_time_bin"] == "181-365",
    "market_segment = Groups": df["market_segment_p"] == "Groups",
    "previous_cancellations_bin = 1": df["previous_cancellations_bin"] == "1",
    "lead_time_bin = >365": df["lead_time_bin"] == ">365",
    # low-risk in report
    "lead_time_bin = 0-7": df["lead_time_bin"] == "0-7",
    "is_repeated_guest = Yes": df["is_repeated_guest_lbl"] == "Yes",
    "market_segment = Direct": df["market_segment_p"] == "Direct",
    "distribution_channel = Direct": df["distribution_channel_p"] == "Direct",
    "market_segment = Corporate": df["market_segment_p"] == "Corporate",
    "adr_bin = 0-50": df["adr_bin"] == "0-50",
    "special_requests_bin = 2+": df["special_requests_bin"] == "2+",
    "special_requests_bin = 1": df["special_requests_bin"] == "1",
    "distribution_channel = Corporate": df["distribution_channel_p"] == "Corporate",
    "customer_type = Transient-Party": df["customer_type_p"] == "Transient-Party",
}

# rows that repeat an earlier row on the mapped (analysed) columns only
mapped_cols = list(col.keys())
dup_mapped = df.duplicated(subset=mapped_cols, keep="first")

out_seg = {}
for name, m in segments.items():
    n = int(m.sum())
    k = int(df.loc[m, "y"].sum())
    l, h = wilson(k, n)
    r = k / n
    if n < config["min_n"]:
        verdict = "too small to judge"
    elif r * 100 >= rate_all * 100 + config["flag_threshold_pp"] and l > rate_all:
        verdict = "high-risk"
    elif r * 100 <= rate_all * 100 - config["flag_threshold_pp"] and h < rate_all:
        verdict = "low-risk"
    else:
        verdict = "not flagged"
    tato = float((df.loc[m, "distribution_channel_p"] == "TA/TO").mean())
    out_seg[name] = {
        "n": n, "cancellations": k, "rate_pct": round(100 * r, 3),
        "ci_low_pct": round(100 * l, 3), "ci_high_pct": round(100 * h, 3),
        "diff_pp": round(100 * (r - rate_all), 3),
        "revenue_at_risk": round(float(df.loc[m & (df["y"] == 1), "rev"].sum()), 2),
        "verdict_by_rule": verdict,
        "ta_to_share_pct": round(100 * tato, 1),
        "dup_share_mapped_cols_pct": round(100 * float(dup_mapped[m].mean()), 1),
    }

# segment sizes per characteristic add up to N
sums = {c: int(df[c].value_counts().sum()) for c in
        ["lead_time_bin", "adr_bin", "special_requests_bin", "previous_cancellations_bin",
         "is_repeated_guest_lbl", "market_segment_p", "distribution_channel_p", "customer_type_p", "meal_p", "hotel_p"]}

# leakage screen: any level with n >= 400 and rate exactly 0 or 1
leak = []
for c in ["lead_time_bin", "adr_bin", "special_requests_bin", "previous_cancellations_bin",
          "is_repeated_guest_lbl", "market_segment_p", "distribution_channel_p", "customer_type_p", "meal_p", "hotel_p"]:
    g = df.groupby(c)["y"].agg(["size", "mean"])
    for lvl, row in g.iterrows():
        if row["size"] >= 400 and row["mean"] in (0.0, 1.0):
            leak.append(f"{c}={lvl}")

result = {
    "filters": log,
    "rows_analysed": N,
    "cancellations": k_all,
    "overall_rate_pct": round(100 * rate_all, 3),
    "overall_ci_pct": [round(100 * lo, 3), round(100 * hi, 3)],
    "revenue_at_risk_overall": round(rev_all, 2),
    "duplicates_on_mapped_columns": int(dup_mapped.sum()),
    "ta_to_share_all_rows_pct": round(100 * float((df["distribution_channel_p"] == "TA/TO").mean()), 1),
    "segments": out_seg,
    "characteristic_sums": sums,
    "leakage_suspects_0_or_100pct": leak,
}
(RUN / "critic_recompute.json").write_text(json.dumps(result, indent=2))
print(json.dumps(result, indent=2))
