"""Turn the raw export into one clean, canonical table.

    .venv/bin/python src/cancel_agent/clean.py <run_dir> [--dedup]

Reads only the mapped columns (never personal-data columns), renames them to the
contract's names, codes the outcome 0/1, applies the row filters (printing the
row count and the reason after each one) and builds the segment bins.
Writes data/derived/<run>/clean[_dedup].csv and <run_dir>/clean_log[_dedup].json.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import StepLog, load_mapping, rel_path, run_paths, source_path, write_json  # noqa: E402
from contract import CONFIG, is_pii  # noqa: E402

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def _bin(x: pd.Series, edges: list[float], integer: bool = True) -> pd.Series:
    """Right-closed bins. Whole-number data: [0,7,30] -> '0-7', '8-30', '>30'. Other data (adr):
    [0,50,100] -> '0-50', '>50-100', '>100', so a value such as 50.5 is covered by its label (M34)."""
    labels, bins = [], [-np.inf]
    for i, e in enumerate(edges[1:], start=1):
        if integer:
            labels.append(f"{int(edges[i - 1] + (0 if i == 1 else 1))}-{int(e)}")
        else:
            labels.append(f"{'' if i == 1 else '>'}{edges[i - 1]:g}-{e:g}")
        bins.append(e)
    labels.append(f">{int(edges[-1])}")
    bins.append(np.inf)
    return pd.cut(x, bins=bins, labels=labels, right=True).astype(str)


def _count_bin(x: pd.Series, top: int) -> pd.Series:
    """0, 1, ..., top+ as strings."""
    x = x.clip(upper=top).astype(int).astype(str)
    return x.where(x != str(top), f"{top}+")


def clean(run_dir, dedup: bool = False) -> pd.DataFrame:
    paths = run_paths(run_dir)
    mapping = load_mapping(paths["run"])
    src = source_path(mapping)
    fields = mapping["fields"]
    log = StepLog()
    suffix = "_dedup" if dedup else ""

    header = list(pd.read_csv(src, nrows=0).columns)
    safe_cols = [c for c in header if not is_pii(c) and c not in mapping.get("dropped_pii", [])]
    raw = pd.read_csv(src, usecols=safe_cols)
    log("load", len(raw), len(raw), f"read {len(safe_cols)} non-personal columns from {src.name}")
    # exact duplicates, judged on every non-personal column (there is no booking ID)
    is_dup = raw.duplicated(keep="first")
    if dedup:
        raw = raw[~is_dup]
        log("dedup", len(is_dup), len(raw), "dropped exact duplicate rows (robustness run)")
        is_dup = is_dup[~is_dup]

    df = raw[[spec["column"] for spec in fields.values()]].copy()
    df.columns = list(fields.keys())
    df["is_dup"] = is_dup.values

    # outcome -> 0/1
    pos = {str(v) for v in fields["is_canceled"]["positive_values"]}
    n0 = len(df)
    df = df[df["is_canceled"].notna()]
    log("outcome_missing", n0, len(df), "outcome is missing")
    df["is_canceled"] = df["is_canceled"].astype(str).isin(pos).astype(int)

    # numeric fields
    for c in ("lead_time", "adr", "adults", "children", "babies", "weekend_nights", "week_nights",
              "nights", "previous_cancellations", "previous_bookings_not_canceled", "special_requests"):
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    party = [c for c in ("adults", "children", "babies") if c in df]
    if party:
        n0 = len(df)
        df = df[df[party].notna().all(axis=1)]
        log("party_missing", n0, len(df), f"missing value in {', '.join(party)}")
        df["party_size"] = df[party].sum(axis=1)
        n0 = len(df)
        df = df[df["party_size"] > 0]
        log("party_zero", n0, len(df), "booking has 0 guests (adults + children + babies = 0)")
    if "nights" not in df and {"weekend_nights", "week_nights"} <= set(df):
        df["nights"] = df["weekend_nights"] + df["week_nights"]
    if "adr" in df:
        n0 = len(df)
        df = df[df["adr"].notna() & (df["adr"] >= 0)]
        log("adr_invalid", n0, len(df), "adr is missing or negative")
        n0 = len(df)
        df = df[df["adr"] <= CONFIG["adr_max"]]
        log("adr_extreme", n0, len(df), f"adr above {CONFIG['adr_max']:.0f} per night (data error)")
    if "lead_time" in df:
        n0 = len(df)
        df = df[df["lead_time"].notna() & (df["lead_time"] >= 0)]
        log("lead_time_invalid", n0, len(df), "lead time missing or negative")

    # sensitivity check for the duplicate definition (M32): rows that repeat an earlier row on the analysed
    # columns alone. The main definition (is_dup) uses every non-personal column, because the file has no
    # booking ID and full-row matching avoids merging distinct bookings that only look alike here.
    dup_analysed = None
    if not dedup:
        dup_analysed = int(df[list(fields.keys())].duplicated(keep="first").sum())
        print(f"[duplicates] {int(df['is_dup'].sum()):,} rows repeat an earlier row on every non-personal column; "
              f"{dup_analysed:,} on the {len(fields)} analysed columns alone (sensitivity check)")

    # segment bins
    if "lead_time" in df:
        df["lead_time_bin"] = _bin(df["lead_time"], CONFIG["lead_time_bins"])
    if "adr" in df:
        df["adr_bin"] = _bin(df["adr"], CONFIG["adr_bins"], integer=False)
    if "nights" in df:
        df["nights_bin"] = _bin(df["nights"].fillna(0), CONFIG["nights_bins"])
    if "party_size" in df:
        df["party_size_bin"] = _count_bin(df["party_size"], 4)
    for c, top in (("previous_cancellations", 2), ("previous_bookings_not_canceled", 2), ("special_requests", 2)):
        if c in df:
            df[f"{c}_bin"] = _count_bin(df[c].fillna(0), top)
    if "is_repeated_guest" in df:
        df["is_repeated_guest"] = df["is_repeated_guest"].map(
            lambda v: "Yes" if str(v).strip().lower() in {"1", "1.0", "yes", "true", "y"} else "No")
    if "arrival_month" in df:
        m = pd.to_numeric(df["arrival_month"], errors="coerce")
        if m.notna().all():
            df["arrival_month"] = m.astype(int).map(lambda i: MONTHS[i - 1])
    if "deposit_type" in df:
        # the deposit table shows the levels as recorded, before pooling (M22); segments use the pooled ones
        df["deposit_type_raw"] = df["deposit_type"].fillna("Unknown").astype(str)
    for c in ("hotel", "deposit_type", "market_segment", "distribution_channel", "customer_type",
              "meal", "arrival_month"):
        if c in df:
            df[c] = df[c].fillna("Unknown").astype(str)
            counts = df[c].value_counts()
            rare = counts[counts < CONFIG["rare_level_min_n"]].index
            if len(rare):
                df[c] = df[c].where(~df[c].isin(rare), "Other")
                print(f"[pool] {c}: pooled {len(rare)} level(s) with n < {CONFIG['rare_level_min_n']} "
                      f"into 'Other': {list(rare)}")

    out = paths["derived"] / f"clean{suffix}.csv"
    df.to_csv(out, index=False)
    write_json(paths["run"] / f"clean_log{suffix}.json",
               {"steps": log.lines, "rows_final": len(df), "output": rel_path(out),
                **({"duplicate_rows_on_analysed_columns": dup_analysed,
                    "analysed_columns": len(fields)} if not dedup else {})})
    print(f"wrote {rel_path(out)} ({len(df):,} rows)")
    return df


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit("usage: clean.py <run_dir> [--dedup]")
    clean(args[0], dedup="--dedup" in args)
