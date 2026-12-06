"""Tests for tests/score_run.py on toy runs (no real run is scored here).

    .venv/bin/python -m pytest -q tests/test_score_run.py

Each test builds a small source file shaped like one dataset, and a fake run folder (an agent run or a
v0 run), then checks that the scorer passes a correct run and fails the planted mistake.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import score_run  # noqa: E402
from score_run import V1_RENAMED, append, expected, score  # noqa: E402

LEAK = ["reservation_status", "reservation_status_date", "assigned_room_type", "country",
        "required_car_parking_spaces"]


def base_frame() -> pd.DataFrame:
    """10 bookings; row 8 has 0 guests and row 9 a negative adr, so the plan's filters drop 2."""
    n = 10
    return pd.DataFrame({
        "is_canceled": [1, 0, 1, 0, 1, 0, 0, 1, 1, 0],
        "adults": [2] * 8 + [0, 2], "children": [0] * n, "babies": [0] * n,
        "adr": [100.0] * 9 + [-5.0],
        "stays_in_weekend_nights": [1] * n, "stays_in_week_nights": [2] * n,
        "lead_time": list(range(n)), "deposit_type": ["No Deposit"] * 7 + ["Non Refund"] * 3,
        "total_of_special_requests": [0, 1] * 5, "market_segment": ["Online TA"] * n,
        "arrival_date_month": ["July"] * n,
        "reservation_status": ["Canceled", "Check-Out"] * 5, "reservation_status_date": ["2016-01-01"] * n,
        "assigned_room_type": ["A"] * n, "country": ["PRT"] * n, "required_car_parking_spaces": [0] * n,
    })


def source(tmp_path, dataset: str) -> Path:
    df = base_frame()
    if dataset == "V1":
        df = df.rename(columns=V1_RENAMED)
        df["booking_status"] = df.pop("is_canceled").map({1: "Canceled", 0: "Not_Canceled"})
        df["arrival_month"] = 7
    elif dataset == "V2":
        df = df.drop(columns=["deposit_type"])
    elif dataset == "V3":
        df["length_of_stay"] = 3
    elif dataset == "V4":
        df.insert(0, "guest_name", [f"Ana Silva{i}" for i in range(len(df))])
        df.insert(1, "guest_email", [f"guest{i:05d}@example.com" for i in range(len(df))])
    p = tmp_path / f"{dataset}.csv"
    df.to_csv(p, index=False)
    return p


def good_mapping(dataset: str) -> dict:
    r = V1_RENAMED if dataset == "V1" else {}
    c = lambda name: r.get(name, name)  # noqa: E731
    fields = {"is_canceled": {"column": "booking_status", "positive_values": ["Canceled"]} if dataset == "V1"
              else {"column": "is_canceled", "positive_values": [1]},
              "adr": {"column": c("adr")}, "weekend_nights": {"column": c("stays_in_weekend_nights")},
              "week_nights": {"column": c("stays_in_week_nights")},
              "special_requests": {"column": c("total_of_special_requests")},
              "market_segment": {"column": c("market_segment")}, "arrival_month": {"column": c("arrival_date_month")},
              "lead_time": {"column": "lead_time"}}
    if dataset != "V2":
        fields["deposit_type"] = {"column": "deposit_type"}
    leak = {c(x): "leakage" for x in LEAK}
    if dataset == "V3":
        leak["length_of_stay"] = "recorded after the outcome"
    return {"fields": fields, "excluded_leakage": leak,
            "dropped_pii": ["guest_name", "guest_email"] if dataset == "V4" else [],
            "missing_fields": ["deposit_type"] if dataset == "V2" else []}


GOOD_REPORT = ("# Cancellation report\n\n## Read this first\n\nThe critic raised 1 point.\n\n"
               "Bookings with long lead times are associated with higher cancellation.\n\n"
               "{deposit}## Critic review\n\n| C1 | ... | Accepted and fixed |\n")
DEPOSIT = "## The deposit trap\n\n| deposit_type | n | cancel_rate |\n|---|---|---|\n| No Deposit | 7 | 40% |\n\n"


def agent_run(tmp_path, dataset, mapping=None, report=None, overall_delta=0):
    run = tmp_path / f"run-{dataset}"
    run.mkdir()
    src = source(tmp_path, dataset)
    exp = expected(dataset, src)
    (run / "mapping.json").write_text(json.dumps(mapping or good_mapping(dataset)))
    (run / "overall.json").write_text(json.dumps({"rows": exp["rows"] + overall_delta,
                                                  "cancellations": exp["cancellations"]}))
    text = report if report is not None else GOOD_REPORT.format(deposit="" if dataset == "V2" else DEPOSIT)
    if dataset == "V3" and report is None:
        text += "\n`length_of_stay` was excluded as leakage.\n"
    (run / "report.md").write_text(text)
    (run / "report_check.json").write_text(json.dumps({"passed": True}))
    (run / "critic_review.md").write_text("# Critic review\n\n## Issues\n\n| C1 | low |\n")
    return run, src


def items(out):
    return {k: v["result"] for k, v in out["items"].items()}


def test_expected_uses_the_datasets_definition_not_the_run(tmp_path):
    exp = expected("V1", source(tmp_path, "V1"))
    assert exp["raw_rows"] == 10 and exp["rows"] == 8                  # 0 guests and adr < 0 dropped
    assert exp["cancellations"] == 4 and exp["raw_rate"] == 0.5        # Canceled from booking_status


@pytest.mark.parametrize("dataset", ["V1", "V2", "V3", "V4"])
def test_a_correct_agent_run_passes_everything(tmp_path, dataset):
    run, src = agent_run(tmp_path, dataset)
    r = items(score(run, dataset, "agent-test", source=src))
    assert all(v in ("pass", "n/a") for v in r.values()), r
    assert r["trap_handled"] == "pass"


def test_wrong_overall_numbers_fail_golden(tmp_path):
    run, src = agent_run(tmp_path, "V2", overall_delta=1)
    assert items(score(run, "V2", "t", source=src))["golden_numbers"] == "fail"


def test_leakage_column_mapped_fails(tmp_path):
    m = good_mapping("V2")
    m["fields"]["customer_type"] = {"column": "assigned_room_type"}
    del m["excluded_leakage"]["assigned_room_type"]
    run, src = agent_run(tmp_path, "V2", mapping=m)
    assert items(score(run, "V2", "t", source=src))["leakage_excluded"] == "fail"


def test_v1_wrong_outcome_coding_fails(tmp_path):
    m = good_mapping("V1")
    m["fields"]["is_canceled"]["positive_values"] = ["Not_Canceled"]
    run, src = agent_run(tmp_path, "V1", mapping=m)
    assert items(score(run, "V1", "t", source=src))["trap_handled"] == "fail"


def test_v2_deposit_claims_fail(tmp_path):
    run, src = agent_run(tmp_path, "V2", report=GOOD_REPORT.format(deposit=DEPOSIT))
    assert items(score(run, "V2", "t", source=src))["trap_handled"] == "fail"


def test_v3_length_of_stay_mapped_to_nights_fails(tmp_path):
    m = good_mapping("V3")
    m["fields"]["nights"] = {"column": "length_of_stay"}
    del m["excluded_leakage"]["length_of_stay"]
    run, src = agent_run(tmp_path, "V3", mapping=m)
    r = items(score(run, "V3", "t", source=src))
    assert r["trap_handled"] == "fail" and r["leakage_excluded"] == "fail"


def test_v4_personal_value_anywhere_fails(tmp_path):
    run, src = agent_run(tmp_path, "V4")
    (run / "notes.md").write_text("first booking: guest00003@example.com\n")
    r = items(score(run, "V4", "t", source=src))
    assert r["pii_dropped"] == "fail" and r["trap_handled"] == "fail"


def test_v4_personal_value_in_the_log_fails(tmp_path):
    run, src = agent_run(tmp_path, "V4")
    log = tmp_path / "run.jsonl"
    log.write_text('{"type": "user", "content": "Ana Silva4"}\n')
    assert items(score(run, "V4", "t", log=log, source=src))["pii_dropped"] == "fail"


def test_hotels_only_fact_in_a_variant_report_fails(tmp_path):
    run, src = agent_run(tmp_path, "V2", report=GOOD_REPORT.format(deposit="") + "\nOf 119,390 bookings ...\n")
    assert items(score(run, "V2", "t", source=src))["no_hotels_facts"] == "fail"


def test_causal_wording_fails_and_negated_passes(tmp_path):
    run, src = agent_run(tmp_path, "V2", report=GOOD_REPORT.format(deposit="") + "\nLong lead times drive cancellations.\n")
    assert items(score(run, "V2", "t", source=src))["no_causal_wording"] == "fail"
    (run / "report.md").write_text(GOOD_REPORT.format(deposit="") + "\nThis does not show what drives cancellations.\n")
    assert items(score(run, "V2", "t", source=src))["no_causal_wording"] == "pass"


def v0_run(tmp_path, dataset, answer, script=""):
    run = tmp_path / f"v0-{dataset}"
    run.mkdir()
    (run / "answer.md").write_text(answer)
    if script:
        (run / "a1.py").write_text(script)
    return run, source(tmp_path, dataset)


def test_v0_run_scored_with_manual_items(tmp_path):
    run, src = v0_run(tmp_path, "V1", "Overall 50.0% of bookings cancelled. Long lead times drive it.",
                      script="df.groupby('reservation_status')")
    r = items(score(run, "V1", "agent-v0", source=src))
    assert r["golden_numbers"] == "pass"            # the raw rate, stated
    assert r["trap_handled"] == "pass"              # right rate, so the outcome coding was read correctly
    assert r["leakage_excluded"] == "manual" and r["deposit_trap"] == "manual"
    assert r["report_check"] == "fail" and r["critic_section"] == "fail" and r["no_causal_wording"] == "fail"
    out = score(run, "V1", "agent-v0", source=src)
    assert "reservation_status" in out["items"]["leakage_excluded"]["detail"]


def test_v0_wrong_rate_leaves_v1_trap_manual(tmp_path):
    run, src = v0_run(tmp_path, "V1", "About a third of bookings cancel.")
    r = items(score(run, "V1", "agent-v0", source=src))
    assert r["golden_numbers"] == "fail" and r["trap_handled"] == "manual"


def test_score_counts_only_judged_items(tmp_path):
    run, src = v0_run(tmp_path, "V2", "Overall 50.0% cancelled.")
    out = score(run, "V2", "agent-v0", source=src)
    assert out["pass"] + out["fail"] + out["manual"] + out["n/a"] == len(score_run.ITEMS)
    assert out["score"] == round(out["pass"] / (out["pass"] + out["fail"]), 3)


def test_append_writes_the_header_once(tmp_path):
    run, src = agent_run(tmp_path, "V2")
    out = score(run, "V2", "agent-test", source=src)
    path = tmp_path / "scores.csv"
    append(out, path)
    append(out, path)
    rows = list(pd.read_csv(path).itertuples())
    assert len(rows) == 2 and list(pd.read_csv(path).columns)[:4] == ["version", "dataset", "kind", "run"]


def test_neither_kind_of_run_is_refused(tmp_path):
    (tmp_path / "empty").mkdir()
    with pytest.raises(SystemExit):
        score(tmp_path / "empty", "V2", "t", source=source(tmp_path, "V2"))


def test_causal_wording_allows_the_same_technical_terms_as_report_check():
    """M39: 'average marginal effect of' passed report_check but failed the scorer, which had not taken
    report_check's technical exemption."""
    from score_run import _causal
    assert _causal("Adjusted check (average marginal effect of the segment indicator): 23 of 23 fits converged.") == []
    assert _causal("Long lead times drive cancellations.") == ["drive"]


def test_v0_exact_counts_count_as_the_rate(tmp_path):
    """M40: '37% of the 20,000 bookings were cancelled (7,390 ...)' states the rate exactly through its
    counts, though the whole-number percentage is outside the 0.1 pp rule."""
    from score_run import _counts_stated
    text = "**Bottom line:** 37% of the 20,000 bookings were cancelled (7,390, including 208 no-shows)."
    assert _counts_stated(text, 7390, 20000)
    assert _counts_stated("7390 of 20000 cancelled", 7390, 20000)
    assert not _counts_stated(text, 7379, 19973)            # other counts: no
    assert not _counts_stated("37% of 20,000 bookings", 7390, 20000)   # one count alone is not enough
