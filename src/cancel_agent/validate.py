"""Check mapping.json against the data contract before any analysis.

    .venv/bin/python src/cancel_agent/validate.py <run_dir>

Stops (exit 1) on structural problems: missing outcome, unknown columns,
personal-data or leakage columns used, outcome coding that does not give 0/1.
Reports (does not stop) row-level rule violations; clean.py removes those rows.
Writes <run_dir>/validation.json, including the SHA-256 of the source file.
"""
from __future__ import annotations

import sys

import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import load_mapping, rel_path, run_paths, sha256, source_path, write_json  # noqa: E402
from contract import FIELDS, LEAKAGE, POST_BOOKING, is_pii, leakage_reason  # noqa: E402


def validate(run_dir) -> dict:
    paths = run_paths(run_dir)
    mapping = load_mapping(paths["run"])
    src = source_path(mapping)
    errors, warnings = [], []

    header = list(pd.read_csv(src, nrows=0).columns)
    fields = mapping.get("fields", {})

    if "is_canceled" not in fields:
        errors.append("no outcome: mapping has no 'is_canceled' field")
    else:
        # the mapped outcome is exempt from the leakage patterns (e.g. 'booking_status' matches 'status'),
        # so it must not also be declared as excluded leakage: that would be a contradictory mapping
        out_col = fields["is_canceled"].get("column")
        if out_col in mapping.get("excluded_leakage", {}):
            errors.append(f"outcome column '{out_col}' is also listed in excluded_leakage")
    for field, spec in fields.items():
        col = spec.get("column")
        if field not in FIELDS:
            errors.append(f"unknown field '{field}' (not in the data contract)")
        if col not in header:
            errors.append(f"field '{field}' maps to column '{col}', which is not in the file")
            continue
        if is_pii(col):
            errors.append(f"column '{col}' looks like personal data and must not be used")
        if col.lower() in POST_BOOKING:
            errors.append(f"column '{col}' is post-booking ({POST_BOOKING[col.lower()]})")
        if field != "is_canceled" and leakage_reason(col):
            errors.append(f"column '{col}' is excluded as leakage: {leakage_reason(col)}")
    if not mapping.get("currency"):
        warnings.append("no 'currency' in mapping.json: money is labelled 'in the file's currency (assumed EUR)'")
    for col in header:
        if col.lower() in LEAKAGE and col not in mapping.get("excluded_leakage", {}):
            warnings.append(f"leakage column '{col}' is present but not listed in excluded_leakage")
        if is_pii(col) and col not in mapping.get("dropped_pii", []):
            errors.append(f"personal-data column '{col}' is not listed in dropped_pii")

    rules = {}
    if not errors:
        usecols = [spec["column"] for spec in fields.values()]
        df = pd.read_csv(src, usecols=usecols)
        df = df.rename(columns={spec["column"]: f for f, spec in fields.items()})
        out = fields["is_canceled"]
        pos = out.get("positive_values")
        if not pos:
            errors.append("is_canceled has no 'positive_values' (which value(s) mean 'cancelled')")
        else:
            vals = df["is_canceled"].dropna().unique().tolist()
            pos_s = {str(v) for v in pos}
            n_pos = df["is_canceled"].astype(str).isin(pos_s).sum()
            rules["outcome_values"] = [str(v) for v in vals]
            rules["outcome_positive_rows"] = int(n_pos)
            if n_pos == 0:
                errors.append(f"no row has a 'cancelled' value {pos}; values found: {vals[:10]}")
            if len(vals) != 2:
                warnings.append(f"outcome has {len(vals)} distinct values {vals[:10]}; "
                                f"all values not in {pos} are treated as 'not cancelled'")
            rules["outcome_missing"] = int(df["is_canceled"].isna().sum())
        num = lambda c: pd.to_numeric(df[c], errors="coerce") if c in df else None  # noqa: E731
        if "lead_time" in df:
            rules["lead_time_negative"] = int((num("lead_time") < 0).sum())
        if "adr" in df:
            rules["adr_negative"] = int((num("adr") < 0).sum())
            rules["adr_missing"] = int(num("adr").isna().sum())
        party = [c for c in ("adults", "children", "babies") if c in df]
        if party:
            rules["party_missing"] = int(df[party].isna().any(axis=1).sum())
            rules["party_zero"] = int((df[party].apply(pd.to_numeric, errors="coerce")
                                       .fillna(0).sum(axis=1) == 0).sum())
        for c in ("weekend_nights", "week_nights", "nights", "previous_cancellations",
                  "previous_bookings_not_canceled", "special_requests"):
            if c in df:
                rules[f"{c}_negative"] = int((num(c) < 0).sum())
        rules["rows"] = int(len(df))

    result = {"source_file": rel_path(src), "source_sha256": sha256(src), "errors": errors,
              "warnings": warnings, "row_rule_counts": rules, "passed": not errors}
    write_json(paths["run"] / "validation.json", result)
    for e in errors:
        print("ERROR:", e)
    for w in warnings:
        print("WARNING:", w)
    print(f"validation {'PASSED' if not errors else 'FAILED'}; row-rule counts: {rules}")
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: validate.py <run_dir>")
    sys.exit(0 if validate(sys.argv[1])["passed"] else 1)
