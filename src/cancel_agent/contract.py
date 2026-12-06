"""Data contract for booking-cancellation analysis.

The single source of truth for:
- the standard (canonical) booking fields and the column names they are often called;
- columns that must never be used (leakage, post-booking, personal data);
- the defaults of the decision rule and the bins.

Usage as a script (reads the header, a type summary, and the distinct values of non-personal
columns with at most 20 values; never a personal-data column, never whole rows):
    .venv/bin/python src/cancel_agent/contract.py suggest <csv> <run_dir | auto>
writes <run_dir>/mapping_suggested.json for the analyst to review. With "auto" the run folder is
results/<file-stem>-<YYYYMMDD-HHMM>/ and its path is printed.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- defaults
CONFIG = {
    "flag_threshold_pp": 10.0,      # segment rate must be >= overall + this (percentage points)
    "min_n": 400,                   # segments smaller than this are "too small to judge"
    "ci_level": 0.95,               # Wilson interval
    "adr_max": 5000.0,              # rows with adr above this are dropped as data errors (file's currency)
    "rare_level_min_n": 100,        # categorical levels smaller than this are pooled into "Other"
    "lead_time_bins": [0, 7, 30, 90, 180, 365],   # -> 0-7, 8-30, 31-90, 91-180, 181-365, >365
    "adr_bins": [0, 50, 100, 150, 200],           # -> 0-50, >50-100, >100-150, >150-200, >200 (file's currency; M34)
    "nights_bins": [0, 2, 4, 7],                  # -> 0-2, 3-4, 5-7, >7
    "seed": 20595,
}

ASSUMED_CURRENCY = "EUR"   # used only in labels, when mapping.json gives no "currency"


def money_label(mapping: dict) -> str:
    """How money is labelled in the report: the mapping's currency, or an explicit assumption."""
    cur = mapping.get("currency")
    return cur if cur else f"in the file's currency (assumed {ASSUMED_CURRENCY})"


BUSINESS_QUESTION = (
    "Which customer and booking characteristics are linked to the highest "
    "cancellation rates, and what should a revenue manager do about them?"
)

# ------------------------------------------------------- canonical fields
# role: outcome | characteristic | money | stay | party | id
FIELDS: dict[str, dict] = {
    "is_canceled": {"role": "outcome", "required": True,
                    "synonyms": ["is_canceled", "is_cancelled", "canceled", "cancelled",
                                 "booking_status", "cancellation", "cancel_flag", "status"]},
    "hotel": {"role": "characteristic", "synonyms": ["hotel", "hotel_type", "property", "property_type"]},
    "lead_time": {"role": "characteristic", "synonyms": ["lead_time", "leadtime", "days_in_advance",
                                                         "booking_window", "lead_days"]},
    "deposit_type": {"role": "characteristic", "synonyms": ["deposit_type", "deposit", "payment_type",
                                                            "prepayment", "rate_condition"]},
    "market_segment": {"role": "characteristic", "synonyms": ["market_segment", "market_segment_type",
                                                              "segment"]},
    "distribution_channel": {"role": "characteristic", "synonyms": ["distribution_channel", "channel",
                                                                    "booking_channel", "source"]},
    "customer_type": {"role": "characteristic", "synonyms": ["customer_type", "guest_type"]},
    "is_repeated_guest": {"role": "characteristic", "synonyms": ["is_repeated_guest", "repeated_guest",
                                                                 "repeat_guest", "returning_guest"]},
    "previous_cancellations": {"role": "characteristic", "synonyms": [
        "previous_cancellations", "no_of_previous_cancellations", "prev_cancellations"]},
    "previous_bookings_not_canceled": {"role": "characteristic", "synonyms": [
        "previous_bookings_not_canceled", "previous_bookings_not_cancelled",
        "no_of_previous_bookings_not_canceled", "no_of_previous_bookings_not_cancelled",
        "prev_bookings_not_canceled"]},
    "meal": {"role": "characteristic", "synonyms": ["meal", "meal_plan", "type_of_meal_plan", "board",
                                                    "board_type", "meal_type"]},
    "special_requests": {"role": "characteristic", "synonyms": [
        "total_of_special_requests", "no_of_special_requests", "special_requests", "requests"]},
    "arrival_month": {"role": "characteristic", "synonyms": ["arrival_date_month", "arrival_month",
                                                             "month"]},
    "adr": {"role": "money", "synonyms": ["adr", "avg_price_per_room", "average_daily_rate",
                                          "price_per_night", "rate"]},
    "weekend_nights": {"role": "stay", "synonyms": ["stays_in_weekend_nights", "no_of_weekend_nights",
                                                    "weekend_nights"]},
    "week_nights": {"role": "stay", "synonyms": ["stays_in_week_nights", "no_of_week_nights",
                                                 "week_nights", "weekday_nights"]},
    "nights": {"role": "stay", "synonyms": ["nights", "length_of_stay", "los", "total_nights"]},
    "adults": {"role": "party", "synonyms": ["adults", "no_of_adults"]},
    "children": {"role": "party", "synonyms": ["children", "no_of_children"]},
    "babies": {"role": "party", "synonyms": ["babies", "no_of_babies", "infants"]},
}

# Characteristics turned into segments, with how they are binned (see clean.py).
SEGMENT_FEATURES = [
    "hotel", "lead_time_bin", "deposit_type", "market_segment", "distribution_channel",
    "customer_type", "is_repeated_guest", "previous_cancellations_bin", "previous_bookings_not_canceled_bin",
    "special_requests_bin", "meal", "arrival_month", "party_size_bin", "nights_bin", "adr_bin",
]

# ------------------------------------------------------- never-use lists
# Known after (or because of) the outcome: using them would "predict" cancellation from itself.
LEAKAGE = {
    "reservation_status": "records the outcome itself (Canceled / Check-Out / No-Show)",
    "reservation_status_date": "date of the final status, known only after the outcome",
    "assigned_room_type": "assigned at check-in, so only complete for guests who arrived",
    "country": "excluded as a precaution: a guest's nationality is often only confirmed at check-in, "
               "so it may be recorded differently for guests who never arrive",
    "required_car_parking_spaces": "excluded as a precaution: parking is often recorded or confirmed at "
                                   "arrival, so it may be filled in only for guests who arrive",
    "required_car_parking_space": "excluded as a precaution: parking is often recorded or confirmed at "
                                  "arrival, so it may be filled in only for guests who arrive",
}
LEAKAGE_PATTERNS = [r"status", r"check_?in", r"check_?out", r"assigned", r"actual", r"arriv(ed|al_status)",
                    r"no_?show", r"refund(ed)?_amount", r"cancel(l)?ation_date", r"canceled_on", r"parking"]
# Can change after the booking is made: kept out of segments and model.
POST_BOOKING = {
    "booking_changes": "can be updated after booking, up to the cancellation or arrival",
    "days_in_waiting_list": "measured until confirmation, may be updated after booking",
}
# Personal data: dropped before any value is read.
PII_TOKENS = {"email", "mail", "phone", "mobile", "telephone", "tel", "card", "credit", "passport",
              "iban", "address", "ssn", "birth", "dob", "surname", "firstname", "lastname"}
NAME_OK_CONTEXT = {"hotel", "property", "room", "agent", "company", "segment", "channel", "rate", "plan"}


def tokens(col: str) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9]+", col.lower()) if t]


def is_pii(col: str) -> bool:
    toks = set(tokens(col))
    if toks & PII_TOKENS:
        return True
    if "name" in toks and not (toks & NAME_OK_CONTEXT):
        return True
    # booking / guest identifiers
    if toks & {"guest", "customer", "client"} and toks & {"id", "number", "no"}:
        return True
    return False


def leakage_reason(col: str) -> str | None:
    c = col.lower()
    # No exemption by name: 'booking_status' matches 'status' here. The column MAPPED as the outcome is
    # exempt by its role (suggest_mapping and validate skip it); the same column used as a characteristic is not.
    if c in LEAKAGE:
        return LEAKAGE[c]
    for pat in LEAKAGE_PATTERNS:
        if re.search(pat, c):
            return f"name matches leakage pattern '{pat}': may be recorded after the outcome"
    return None


def suggest_mapping(columns: list[str]) -> dict:
    """Deterministic first guess at the mapping, from column names only."""
    lower = {c.lower(): c for c in columns}
    mapping, used = {}, set()
    for field, spec in FIELDS.items():
        for syn in spec["synonyms"]:
            if syn in lower and lower[syn] not in used:
                if field != "is_canceled" and leakage_reason(lower[syn]):
                    continue
                mapping[field] = {"column": lower[syn]}
                used.add(lower[syn])
                break
    pii = [c for c in columns if is_pii(c)]
    leak = {c: leakage_reason(c) for c in columns
            if c not in used and c not in pii and leakage_reason(c)}
    post = {c: POST_BOOKING[c.lower()] for c in columns if c.lower() in POST_BOOKING}
    unmapped = [c for c in columns if c not in used and c not in pii and c not in leak and c not in post]
    missing = [f for f in FIELDS if f not in mapping]
    return {"fields": mapping, "currency": None, "dropped_pii": pii, "excluded_leakage": leak,
            "excluded_post_booking": post, "unmapped": unmapped, "missing_fields": missing}


MAX_DISTINCT = 20   # columns with at most this many values have them listed in mapping_suggested.json


def _header_and_types(csv: str) -> tuple[list[str], dict]:
    import pandas as pd
    head = pd.read_csv(csv, nrows=0)
    cols = list(head.columns)
    safe = [c for c in cols if not is_pii(c)]
    sample = pd.read_csv(csv, usecols=safe, nrows=2000)
    types = {c: str(sample[c].dtype) for c in safe}
    return cols, types


def distinct_values(csv: str, max_levels: int = MAX_DISTINCT) -> dict[str, list[str]]:
    """Values of every non-personal column with at most max_levels distinct values (whole file).
    Lets the analyst see which outcome value means 'cancelled' without reading rows; personal-data
    columns are never read, and columns with many values (IDs, prices, dates) are not listed."""
    import pandas as pd
    cols = list(pd.read_csv(csv, nrows=0).columns)
    safe = [c for c in cols if not is_pii(c)]
    df = pd.read_csv(csv, usecols=safe, dtype=str, keep_default_na=False)
    out = {}
    for c in safe:
        vals = df[c].unique()
        if len(vals) <= max_levels:
            out[c] = sorted(str(v) for v in vals)
    return out


def new_run_dir(csv: str) -> Path:
    """results/<file-stem>-<YYYYMMDD-HHMM>/ under the project root (a suffix is added if it exists)."""
    from datetime import datetime
    root = Path(__file__).resolve().parents[2]
    base = root / "results" / f"{Path(csv).stem}-{datetime.now():%Y%m%d-%H%M}"
    run, i = base, 2
    while run.exists():
        run, i = base.with_name(f"{base.name}-{i}"), i + 1
    return run


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "suggest":
        sys.exit("usage: contract.py suggest <csv> <run_dir | auto>")
    csv = sys.argv[2]
    run_dir = new_run_dir(csv) if sys.argv[3] == "auto" else Path(sys.argv[3])
    run_dir.mkdir(parents=True, exist_ok=True)
    from common import rel_path  # paths in files and the log are relative to the project (M16)
    print(f"run folder: {rel_path(run_dir)}")
    cols, types = _header_and_types(csv)
    out = suggest_mapping(cols)
    out["source_file"] = rel_path(csv)
    out["column_types"] = types
    out["distinct_values"] = distinct_values(csv)
    out["note"] = ("Suggested from column names only. The analyst must check the outcome coding "
                   "(which value means 'cancelled'), set 'currency' (ISO code such as 'EUR') only if the "
                   "file or the manager states it, and confirm every mapping before running.")
    (run_dir / "mapping_suggested.json").write_text(json.dumps(out, indent=2))
    print(f"columns: {len(cols)} | mapped: {len(out['fields'])} | personal data dropped: {out['dropped_pii']}")
    print(f"excluded as leakage: {list(out['excluded_leakage'])}")
    print(f"excluded as post-booking: {list(out['excluded_post_booking'])}")
    print(f"missing fields: {out['missing_fields']}")
    print(f"wrote {rel_path(run_dir / 'mapping_suggested.json')}")
