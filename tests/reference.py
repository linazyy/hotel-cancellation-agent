"""Independent recomputation of the headline numbers for data/raw/hotels.csv.

    .venv/bin/python tests/reference.py

Deliberately shares NO code with src/cancel_agent/: it re-implements the plan's
filters and bins with plain boolean masks, so a bug in the agent's tools cannot
silently repeat here. Writes results/reference/hotels_reference.csv
(metric, group, n, cancellations, rate) for the tests and for the hand check in Excel.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "hotels.csv"
OUT = ROOT / "results" / "reference"


def filtered(raw: pd.DataFrame) -> pd.DataFrame:
    d = raw[raw["children"].notna()]
    d = d[(d["adults"] + d["children"] + d["babies"]) > 0]
    d = d[(d["adr"] >= 0) & (d["adr"] <= 5000)]
    return d


def lead_group(lt: pd.Series) -> pd.Series:
    out = pd.Series(">365", index=lt.index)
    out[lt <= 365] = "181-365"
    out[lt <= 180] = "91-180"
    out[lt <= 90] = "31-90"
    out[lt <= 30] = "8-30"
    out[lt <= 7] = "0-7"
    return out


def reference() -> pd.DataFrame:
    raw = pd.read_csv(RAW)
    d = filtered(raw)
    rows = [{"metric": "rows_raw", "group": "all", "n": len(raw), "cancellations": int(raw.is_canceled.sum()),
             "rate": raw.is_canceled.mean()},
            {"metric": "overall", "group": "all", "n": len(d), "cancellations": int(d.is_canceled.sum()),
             "rate": d.is_canceled.mean()}]
    groups = {"deposit_type": d["deposit_type"], "lead_time_bin": lead_group(d["lead_time"]),
              "market_segment": d["market_segment"], "hotel": d["hotel"]}
    for name, g in groups.items():
        for level in sorted(g.unique()):
            mask = g == level
            rows.append({"metric": name, "group": level, "n": int(mask.sum()),
                         "cancellations": int(d.loc[mask, "is_canceled"].sum()),
                         "rate": d.loc[mask, "is_canceled"].mean()})
    # evidence for the precautionary exclusions in plan.md (country, parking): not used by the agent
    prt = d["country"] == "PRT"
    park = d["required_car_parking_spaces"] > 0
    for metric, mask, a, b in (("country_excluded", prt, "PRT", "not PRT"),
                               ("parking_excluded", park, "1+ spaces", "0 spaces")):
        for level, m in ((a, mask), (b, ~mask)):
            rows.append({"metric": metric, "group": level, "n": int(m.sum()),
                         "cancellations": int(d.loc[m, "is_canceled"].sum()), "rate": d.loc[m, "is_canceled"].mean()})
    for status, g in raw.groupby("reservation_status"):   # how the outcome is coded (raw rows)
        rows.append({"metric": "outcome_by_reservation_status", "group": status, "n": len(g),
                     "cancellations": int(g["is_canceled"].sum()), "rate": g["is_canceled"].mean()})
    rp = raw["required_car_parking_spaces"] > 0
    rows.append({"metric": "parking_excluded_raw", "group": "1+ spaces", "n": int(rp.sum()),
                 "cancellations": int(raw.loc[rp, "is_canceled"].sum()), "rate": raw.loc[rp, "is_canceled"].mean()})
    for level, m in (("cancelled", d["is_canceled"] == 1), ("kept", d["is_canceled"] == 0)):
        rows.append({"metric": "country_PRT_share", "group": level, "n": int(m.sum()),
                     "cancellations": int((m & prt).sum()), "rate": (m & prt).sum() / m.sum()})
    dup = raw.duplicated()
    rows.append({"metric": "duplicate_rows_raw", "group": "exact copies of an earlier row", "n": int(dup.sum()),
                 "cancellations": int(raw.loc[dup, "is_canceled"].sum()), "rate": dup.mean()})
    dedup = filtered(raw.drop_duplicates())
    rows.append({"metric": "overall_dedup", "group": "all", "n": len(dedup),
                 "cancellations": int(dedup.is_canceled.sum()), "rate": dedup.is_canceled.mean()})
    out = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT / "hotels_reference.csv", index=False)
    return out


def profile() -> pd.DataFrame:
    """One row per raw column: type, missing, range or levels. Cited by data/README.md."""
    raw = pd.read_csv(RAW, keep_default_na=False, na_values=[""], dtype=str)
    rows = []
    for c in raw.columns:
        s = raw[c]
        num = pd.to_numeric(s, errors="coerce")
        text = sorted(s[num.isna()].unique().tolist())
        r = {"column": c, "rows": len(s), "distinct": s.nunique()}
        if num.notna().mean() > 0.99:
            r.update({"kind": "numeric", "min": num.min(), "median": num.median(), "max": num.max(),
                      "non_numeric_values": "; ".join(f"{t} ({int((s == t).sum())})" for t in text)})
        else:
            vc = s.value_counts()
            r.update({"kind": "text", "top_levels": "; ".join(f"{k} ({v})" for k, v in vc.head(8).items()),
                      "NULL_count": int((s == "NULL").sum()), "Undefined_count": int((s == "Undefined").sum())})
        rows.append(r)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "hotels_columns.csv", index=False)
    return out


if __name__ == "__main__":
    print(reference().to_string(index=False))
    print(profile().to_string(index=False))
