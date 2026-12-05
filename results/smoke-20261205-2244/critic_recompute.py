"""Critic's independent recomputation for this run.

Reads only RUN/mapping.json and the mapped columns of the source file.
Writes RUN/critic_recompute.json and prints the numbers.
Written by the critic, not derived from the pipeline code.
"""
import json
import math
import re
import sys
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parent
ROOT = RUN.parent.parent

mapping = json.loads((RUN / "mapping.json").read_text())
config = json.loads((RUN / "config.json").read_text())
fields = mapping["fields"]
col = {k: v["column"] for k, v in fields.items()}
pii = set(mapping.get("dropped_pii", []))
assert not (set(col.values()) & pii), "a mapped column is listed as personal data"

src = ROOT / mapping["source_file"]
usecols = sorted(set(col.values()))
raw = pd.read_csv(src, usecols=usecols)
print(f"loaded {len(raw)} rows, {len(usecols)} mapped columns: {usecols}")

df = pd.DataFrame({k: raw[c] for k, c in col.items()})

# outcome coding
pos = fields["is_canceled"]["positive_values"]
pos_set = set(pos) | {str(p) for p in pos}
df["y"] = df["is_canceled"].apply(lambda v: pd.notna(v) and (v in pos_set or str(v) in pos_set)).astype(int)

filters = []


def apply(mask_drop, reason):
    global df
    before = len(df)
    df = df.loc[~mask_drop].copy()
    filters.append({"reason": reason, "before": before, "after": len(df), "removed": before - len(df)})
    print(f"filter '{reason}': {before} -> {len(df)} (removed {before - len(df)})")


apply(df["is_canceled"].isna(), "outcome missing")
party_cols = ["adults", "children", "babies"]
apply(df[party_cols].isna().any(axis=1), "missing adults/children/babies")
apply((df["adults"] + df["children"] + df["babies"]) == 0, "party size 0")
apply(df["adr"].isna() | (df["adr"] < 0), "adr missing or negative")
apply(df["adr"] > config["adr_max"], "adr above 5000")
apply(df["lead_time"].isna() | (df["lead_time"] < 0), "lead time missing or negative")

N = len(df)
df["nights"] = df["weekend_nights"] + df["week_nights"]
df["party"] = df["adults"] + df["children"] + df["babies"]
df["rev"] = df["adr"] * df["nights"]


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def bin_numeric(s, edges):
    # right-closed bins as labelled in the report: 0-7, 8-30, ..., >last
    labels = []
    for i, e in enumerate(edges):
        if i == 0:
            continue
        lo = edges[i - 1]
        labels.append(f"{lo}-{e}" if i == 1 else f"{lo + 1}-{e}")
    labels.append(f">{edges[-1]}")
    out = pd.Series(index=s.index, dtype=object)
    out[s <= edges[1]] = labels[0]
    for i in range(2, len(edges)):
        out[(s > edges[i - 1]) & (s <= edges[i])] = labels[i - 1]
    out[s > edges[-1]] = labels[-1]
    return out


def count_bin(s, top):
    s = s.astype(int)
    out = s.astype(str)
    out[s >= top] = f"{top}+"
    return out


def pool(s, min_n):
    s = s.fillna("Unknown").astype(str)
    vc = s.value_counts()
    rare = vc[vc < min_n].index
    return s.where(~s.isin(rare), "Other")


def build(d):
    seg = pd.DataFrame(index=d.index)
    for c in ["hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type", "meal"]:
        seg[c] = pool(d[c], config["rare_level_min_n"])
    # yes/no flag: not pooled (pooling one of two levels into "Other" would only rename it)
    seg["is_repeated_guest"] = d["is_repeated_guest"].map({1: "Yes", 0: "No"}).fillna("Unknown")
    seg["arrival_month"] = pool(d["arrival_month"], config["rare_level_min_n"])
    seg["lead_time_bin"] = bin_numeric(d["lead_time"], config["lead_time_bins"])
    seg["adr_bin"] = bin_numeric(d["adr"], config["adr_bins"])
    seg["nights_bin"] = bin_numeric(d["nights"], config["nights_bins"])
    p = d["party"].astype(int)
    seg["party_size_bin"] = p.astype(str).where(p < 4, "4+")
    seg["previous_cancellations_bin"] = count_bin(d["previous_cancellations"], 2)
    seg["previous_bookings_not_canceled_bin"] = count_bin(d["previous_bookings_not_canceled"], 2)
    seg["special_requests_bin"] = count_bin(d["special_requests"], 2)
    return seg


def segment_table(d):
    seg = build(d)
    n_all = len(d)
    overall = d["y"].mean()
    rows = []
    for c in seg.columns:
        if seg[c].nunique() < 2:
            rows.append({"characteristic": c, "level": "ALL", "n": n_all, "note": "single level, not analysable"})
            continue
        for lvl, g in d.groupby(seg[c]):
            n = len(g)
            k = int(g["y"].sum())
            lo, hi = wilson(k, n)
            r = k / n
            diff = (r - overall) * 100
            if n < config["min_n"]:
                v = "too small to judge"
            elif diff >= config["flag_threshold_pp"] and lo > overall:
                v = "high-risk"
            elif diff <= -config["flag_threshold_pp"] and hi < overall:
                v = "low-risk"
            else:
                v = "not flagged"
            rows.append({"characteristic": c, "level": str(lvl), "n": n, "cancellations": k, "rate": r,
                         "ci_low": lo, "ci_high": hi, "diff_pp": diff,
                         "revenue_at_risk": float(g.loc[g["y"] == 1, "rev"].sum()), "verdict": v})
    return seg, pd.DataFrame(rows)


seg, tab = segment_table(df)
k = int(df["y"].sum())
lo, hi = wilson(k, N)
overall = {"rows": N, "cancellations": k, "rate": k / N, "ci_low": lo, "ci_high": hi,
           "revenue_at_risk": float(df.loc[df["y"] == 1, "rev"].sum())}
print("\noverall:", json.dumps(overall, indent=1))

tested = tab[tab["level"] != "ALL"]
counts = tested["verdict"].value_counts().to_dict()
print("segments tested:", len(tested), counts)
print("\nflagged (high/low-risk):")
print(tested[tested["verdict"].isin(["high-risk", "low-risk"])].to_string())

# sizes per characteristic add up to N
sums = tested.groupby("characteristic")["n"].sum().to_dict()
print("\nsizes per characteristic:", sums)

# leakage suspects: 0% or 100% with n >= 400
leak = tested[((tested["rate"] == 0) | (tested["rate"] == 1)) & (tested["n"] >= 400)]
print("leakage suspects:", leak[["characteristic", "level", "n", "rate"]].to_dict("records"))

# deposit composition (raw market segments for deposit vs no-deposit bookings)
dep = {}
for lvl, g in df.groupby(seg["deposit_type"]):
    dep[lvl] = {
        "n": len(g), "rate": float(g["y"].mean()), "median_lead_time": float(g["lead_time"].median()),
        "raw_deposit_types": g["deposit_type"].value_counts().to_dict(),
        "raw_market_segment": g["market_segment"].value_counts().to_dict(),
        "raw_distribution_channel": g["distribution_channel"].value_counts().to_dict(),
        "raw_customer_type": g["customer_type"].value_counts().to_dict(),
    }
print("\ndeposit composition:", json.dumps(dep, indent=1))

# raw market segment and customer type counts (to see what 'Other' pools)
pooled = {c: df[c].astype(str).value_counts().to_dict() for c in
          ["market_segment", "distribution_channel", "customer_type", "meal", "arrival_month"]}

# duplicates: on mapped columns only (critic cannot read the other columns)
dup_mask = df.drop(columns=["y"]).duplicated(keep="first")
dd = df.loc[~dup_mask].copy()
seg_d, tab_d = segment_table(dd)
nd = tab_d[(tab_d["characteristic"] == "deposit_type") & (tab_d["level"] == "No Deposit")].iloc[0].to_dict()
dedup = {"note": "duplicates over the mapped columns only, among the rows left after filters",
         "duplicate_rows": int(dup_mask.sum()), "rows": len(dd), "rate": float(dd["y"].mean()),
         "no_deposit": nd,
         "verdict_counts": tab_d[tab_d["level"] != "ALL"]["verdict"].value_counts().to_dict()}
print("\ndedup (mapped cols):", json.dumps(dedup, indent=1, default=str))

# compare every segment with the report's segments.csv and the 'too small' list in report.md
pipe = pd.read_csv(RUN / "segments.csv")
m = tested.merge(pipe, on=["characteristic", "level"], how="outer", suffixes=("_critic", "_report"), indicator=True)
m["d_n"] = m["n_critic"] - m["n_report"]
m["d_rate_pp"] = (m["rate_critic"] - m["rate_report"]) * 100
m["verdict_match"] = m["verdict_critic"] == m["verdict_report"]
diffs = m[(m["_merge"] != "both") | (m["d_n"] != 0) | (m["d_rate_pp"].abs() > 0.1) | (~m["verdict_match"])]
print("\nsegments differing from segments.csv:", len(diffs))
if len(diffs):
    print(diffs.to_string())

report = (RUN / "report.md").read_text().splitlines()
small_line = next(l for l in report if "(n = " in l and "lead_time_bin" in l)
listed = {(a.strip(), b.strip()): int(n) for a, b, n in re.findall(r"([a-z_]+) = ([^()]+?) \(n = (\d+)\)", small_line)}
mine_small = {(r.characteristic, r.level): r.n for r in tested.itertuples() if r.verdict == "too small to judge"}
small_check = {"listed": len(listed), "recomputed": len(mine_small),
               "mismatch": [f"{k}: report {listed.get(k)} vs critic {mine_small.get(k)}"
                            for k in set(listed) | set(mine_small) if listed.get(k) != mine_small.get(k)]}
print("too-small list check:", small_check)

out = {
    "filters": filters,
    "overall": overall,
    "segments_tested": int(len(tested)),
    "verdict_counts": counts,
    "not_analysable": tab[tab["level"] == "ALL"]["characteristic"].tolist(),
    "flagged_segments": tested[tested["verdict"].isin(["high-risk", "low-risk"])].to_dict("records"),
    "hypothesis_bins": tested[tested["characteristic"].isin(
        ["lead_time_bin", "special_requests_bin", "previous_cancellations_bin",
         "previous_bookings_not_canceled_bin"])].to_dict("records"),
    "sizes_per_characteristic": {k: int(v) for k, v in sums.items()},
    "leakage_suspects": leak[["characteristic", "level", "n", "rate"]].to_dict("records"),
    "deposit_composition": dep,
    "raw_level_counts": pooled,
    "dedup_mapped_columns": dedup,
    "segments_differing_from_segments_csv": int(len(diffs)),
    "too_small_list_check": small_check,
    "all_segments": tested.to_dict("records"),
}
(RUN / "critic_recompute.json").write_text(json.dumps(out, indent=2, default=str))
print("\nwrote", RUN / "critic_recompute.json")
