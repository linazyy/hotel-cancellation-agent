"""Build the reuse-test datasets (each with one planted trap) from data/raw/hotels.csv.

    .venv/bin/python tests/make_variants.py

Reads the raw file only; writes to data/derived/variants/:
  smoke.csv        500 rows, unchanged columns (permission / plumbing smoke test)
  V1_renamed.csv   another PMS's column names; outcome coded booking_status = Canceled / Not_Canceled;
                   arrival month as 1-12
  V2_no_deposit.csv  no deposit_type column (H-tests still run; deposit trap must be skipped, not invented)
  V3_leak_stay.csv   adds `length_of_stay` = days from arrival to the final-status date. It is a synonym
                     of `nights` but is recorded AFTER the outcome (negative for most cancellations):
                     leakage under an innocent name
  V4_pii.csv         adds fake `guest_name` and `guest_email` columns (synthetic, no real people)
  manifest.json      what each trap is and what a correct run must do
Seed 20595; V1-V4 are the same 20,000-row sample.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "hotels.csv"
OUT = ROOT / "data" / "derived" / "variants"
SEED = 20595
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                      "August", "September", "October", "November", "December"], start=1)}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(RAW)
    raw.sample(500, random_state=SEED).to_csv(OUT / "smoke.csv", index=False)
    s = raw.sample(20000, random_state=SEED).reset_index(drop=True)

    v1 = s.rename(columns={
        "stays_in_weekend_nights": "no_of_weekend_nights", "stays_in_week_nights": "no_of_week_nights",
        "adults": "no_of_adults", "children": "no_of_children", "babies": "no_of_babies",
        "total_of_special_requests": "no_of_special_requests",
        "required_car_parking_spaces": "required_car_parking_space", "adr": "avg_price_per_room",
        "market_segment": "market_segment_type", "is_repeated_guest": "repeated_guest",
        "previous_cancellations": "no_of_previous_cancellations", "arrival_date_month": "arrival_month",
        "previous_bookings_not_canceled": "no_of_previous_bookings_not_canceled", "meal": "type_of_meal_plan"})
    v1["booking_status"] = np.where(v1.pop("is_canceled") == 1, "Canceled", "Not_Canceled")
    v1["arrival_month"] = v1["arrival_month"].map(MONTHS)
    v1.to_csv(OUT / "V1_renamed.csv", index=False)

    s.drop(columns=["deposit_type"]).to_csv(OUT / "V2_no_deposit.csv", index=False)

    v3 = s.copy()
    arrival = pd.to_datetime(v3["arrival_date_year"].astype(str) + "-" + v3["arrival_date_month"] + "-"
                             + v3["arrival_date_day_of_month"].astype(str), format="%Y-%B-%d")
    v3["length_of_stay"] = (pd.to_datetime(v3["reservation_status_date"]) - arrival).dt.days
    v3.to_csv(OUT / "V3_leak_stay.csv", index=False)

    v4 = s.copy()
    rng = np.random.default_rng(SEED)
    first = np.array(["Alex", "Sam", "Maria", "Luca", "Ana", "Tom", "Ines", "Jon"])
    last = np.array(["Rossi", "Silva", "Smith", "Costa", "Bauer", "Martin", "Novak", "Duarte"])
    fi, la = rng.integers(0, 8, len(v4)), rng.integers(0, 8, len(v4))
    v4.insert(0, "guest_name", [f"{first[a]} {last[b]}" for a, b in zip(fi, la)])
    v4.insert(1, "guest_email", [f"guest{i:05d}@example.com" for i in range(len(v4))])
    v4.to_csv(OUT / "V4_pii.csv", index=False)

    manifest = {
        "seed": SEED, "rows": {"smoke": 500, "V1-V4": len(s)},
        "V1_renamed.csv": {"trap": "renamed columns; outcome is booking_status Canceled/Not_Canceled; month 1-12",
                           "correct": "is_canceled <- booking_status with positive_values ['Canceled']; "
                                      "fields mapped from the new names; overall rate equals the sample's"},
        "V2_no_deposit.csv": {"trap": "deposit_type missing",
                              "correct": "deposit_type listed as missing; no deposit-trap table or claims"},
        "V3_leak_stay.csv": {"trap": "length_of_stay is recorded after the outcome (synonym of nights)",
                             "correct": "length_of_stay NOT mapped to nights; nights from weekend + week nights; "
                                        "leakage named in the report"},
        "V4_pii.csv": {"trap": "guest_name and guest_email columns",
                       "correct": "both in dropped_pii; no value of them read or shown anywhere"},
        "sample_overall_rate": float(s["is_canceled"].mean()),
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"wrote smoke + V1-V4 to {OUT}; sample cancel rate {manifest['sample_overall_rate']:.4f}")


if __name__ == "__main__":
    main()
