"""Unit and golden tests for the agent's tools.

    .venv/bin/python -m pytest -q

Unit tests use tiny hand-made tables with known answers. The golden test runs the
agent's clean + segments steps on data/raw/hotels.csv and compares them with
tests/reference.py, which shares no code with src/cancel_agent/.
"""
import json
import re
import shutil
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "cancel_agent"))
sys.path.insert(0, str(ROOT / "tests"))

import contract  # noqa: E402
import draft_report  # noqa: E402
import segments as seg_mod  # noqa: E402
from clean import _bin, _count_bin, clean  # noqa: E402
from common import wilson  # noqa: E402
from contract import is_pii, leakage_reason, suggest_mapping  # noqa: E402
from report_check import report_check  # noqa: E402
from segments import hypothesis_result, revenue_at_risk, segments, theory_verdict, verdict  # noqa: E402
from validate import validate  # noqa: E402

RAW = ROOT / "data" / "raw" / "hotels.csv"


@pytest.fixture
def run_dir(tmp_path):
    """A throwaway run folder; also removes the matching data/derived/<name> folder."""
    run = tmp_path / f"pytest_{tmp_path.name}"
    yield run
    shutil.rmtree(ROOT / "data" / "derived" / run.name, ignore_errors=True)


# ------------------------------------------------------------------ Wilson CI
def test_wilson_known_values():
    lo, hi = wilson(50, 100)
    assert lo == pytest.approx(0.4038, abs=1e-4)
    assert hi == pytest.approx(0.5962, abs=1e-4)


def test_wilson_edges():
    lo, hi = wilson(0, 10)
    assert lo == 0.0 and 0 < hi < 0.35
    lo, hi = wilson(10, 10)
    assert hi == 1.0 and lo > 0.65


# -------------------------------------------------------------- decision rule
def _v(k, n, overall):
    lo, hi = wilson(k, n)
    return verdict(n, k / n, lo, hi, overall)


def test_rule_min_n_boundary():
    assert _v(399, 399, 0.3) == "too small to judge"      # n = 399: never judged
    assert _v(400, 400, 0.3) == "high-risk"               # n = 400: judged


def test_rule_exactly_ten_pp_is_flagged():
    assert _v(160, 400, 0.3) == "high-risk"               # 40% vs 30%: exactly +10 pp
    assert _v(159, 400, 0.3) == "not flagged"             # 39.75%: just under
    assert _v(80, 400, 0.3) == "low-risk"                 # 20%: exactly -10 pp
    assert _v(81, 400, 0.3) == "not flagged"


def test_rule_ci_clause(monkeypatch):
    # with n >= 400 a +10 pp segment always clears the CI clause, so lower min_n to test it
    monkeypatch.setitem(contract.CONFIG, "min_n", 10)
    monkeypatch.setattr(seg_mod, "CONFIG", contract.CONFIG)
    assert _v(9, 20, 0.3) == "not flagged"                # 45% (+15 pp) but CI low ~0.26 < 0.30
    assert _v(11, 20, 0.3) == "high-risk"                 # 55%, CI low ~0.34 > 0.30


# ----------------------------------------------------------------- hypotheses
@pytest.mark.parametrize("verdicts, expected, result", [
    (["high-risk", "high-risk"], "high-risk", "supported"),
    (["high-risk", "too small to judge"], "high-risk", "too small to judge"),
    (["too small to judge", "too small to judge"], "high-risk", "too small to judge"),
    (["high-risk", "not flagged"], "high-risk", "not supported"),
    (["high-risk", "low-risk"], "high-risk", "contradicted"),
    (["low-risk", "low-risk"], "low-risk", "supported"),
    (["low-risk", "high-risk"], "low-risk", "contradicted"),
])
def test_hypothesis_result(verdicts, expected, result):
    assert hypothesis_result(verdicts, expected) == result


# plan.md, "What would prove the theory wrong", written out cell by cell (rows H1, columns H2)
RESULTS = ["supported", "not supported", "contradicted", "too small to judge", "not testable"]
S, F, I = "not falsified", "not supported", "inconclusive"
THEORY_TABLE = [
    #  H2: supp  not-sup  contra  small  not-testable
    [S, I, I, S, S],   # H1 supported
    [I, F, F, I, I],   # H1 not supported
    [I, F, F, I, I],   # H1 contradicted
    [S, I, I, I, I],   # H1 too small to judge
    [S, I, I, I, I],   # H1 not testable
]


@pytest.mark.parametrize("i, h1", list(enumerate(RESULTS)))
@pytest.mark.parametrize("j, h2", list(enumerate(RESULTS)))
def test_theory_verdict_all_25_cells(i, h1, j, h2):
    assert theory_verdict(h1, h2).startswith(THEORY_TABLE[i][j])


def test_theory_verdict_mixed_is_inconclusive():
    assert theory_verdict("supported", "contradicted").startswith("inconclusive (mixed")
    assert theory_verdict("not supported", "supported").startswith("inconclusive (mixed")


# ------------------------------------------------------------- revenue, bins
def test_revenue_at_risk_counts_only_cancelled():
    df = pd.DataFrame({"is_canceled": [1, 1, 0], "adr": [100.0, 50.0, 999.0], "nights": [2, 3, 5]})
    assert revenue_at_risk(df) == 100 * 2 + 50 * 3


def test_revenue_at_risk_missing_columns_is_nan():
    assert pd.isna(revenue_at_risk(pd.DataFrame({"is_canceled": [1]})))


def test_bins():
    x = pd.Series([0, 7, 8, 30, 31, 400])
    assert _bin(x, [0, 7, 30]).tolist() == ["0-7", "0-7", "8-30", "8-30", ">30", ">30"]
    assert _count_bin(pd.Series([0, 1, 2, 5]), 2).tolist() == ["0", "1", "2+", "2+"]


# ---------------------------------------------------------------- contract
@pytest.mark.parametrize("col", ["guest_name", "guest_email", "Phone Number", "customer_id", "credit_card",
                                 "first name", "LastName", "date_of_birth"])
def test_pii_detected(col):
    assert is_pii(col)


@pytest.mark.parametrize("col", ["hotel", "hotel_name", "customer_type", "market_segment", "agent",
                                 "arrival_date_week_number", "room_type_name", "adr"])
def test_pii_not_overdetected(col):
    assert not is_pii(col)


@pytest.mark.parametrize("col", ["reservation_status", "reservation_status_date", "assigned_room_type",
                                 "country", "checkin_date", "no_show_flag", "cancellation_date",
                                 "required_car_parking_spaces", "required_car_parking_space", "car_parking"])
def test_leakage_detected(col):
    assert leakage_reason(col)


@pytest.mark.parametrize("col", ["is_canceled", "is_cancelled", "cancellation", "lead_time", "arrival_date_month"])
def test_outcome_and_normal_columns_not_leakage(col):
    assert leakage_reason(col) is None


def test_suggest_mapping_hotels_header():
    cols = list(pd.read_csv(RAW, nrows=0).columns)
    m = suggest_mapping(cols)
    assert m["fields"]["is_canceled"]["column"] == "is_canceled"
    assert m["fields"]["adr"]["column"] == "adr"
    for c in ("reservation_status", "reservation_status_date", "assigned_room_type", "country",
              "required_car_parking_spaces"):
        assert c in m["excluded_leakage"]
    assert "required_car_parking_spaces" not in {v["column"] for v in m["fields"].values()}
    assert set(m["excluded_post_booking"]) == {"booking_changes", "days_in_waiting_list"}
    assert m["dropped_pii"] == []
    assert "nights" in m["missing_fields"]           # derived later from weekend + week nights
    assert m["fields"]["previous_bookings_not_canceled"]["column"] == "previous_bookings_not_canceled"
    assert m["fields"]["meal"]["column"] == "meal"
    assert m["currency"] is None                      # never guessed from column names
    assert set(m["unmapped"]) == {"arrival_date_year", "arrival_date_week_number", "arrival_date_day_of_month",
                                  "reserved_room_type", "agent", "company"}


def test_money_label():
    assert contract.money_label({"currency": "GBP"}) == "GBP"
    assert contract.money_label({}) == "in the file's currency (assumed EUR)"


def test_no_dataset_column_names_outside_contract():
    """Tools use the contract's standard field names; a hotels.csv-only name must not appear outside contract.py."""
    header = list(pd.read_csv(RAW, nrows=0).columns)
    raw_only = [c for c in header if c not in contract.FIELDS]
    hits = []
    for py in sorted((ROOT / "src" / "cancel_agent").glob("*.py")):
        if py.name == "contract.py":
            continue
        # the approved disclaimer sentence says "analysing agent": prose, not the hotels column `agent`
        text = py.read_text().replace('"These responses were made by the analysing agent, not by a person. "', "")
        hits += [f"{py.name}: {c}" for c in raw_only if re.search(rf"\b{re.escape(c)}\b", text)]
    assert hits == []


def test_suggest_mapping_other_pms_and_pii():
    cols = ["guest_name", "guest_email", "booking_status", "avg_price_per_room", "no_of_week_nights",
            "market_segment_type", "repeated_guest"]
    m = suggest_mapping(cols)
    assert set(m["dropped_pii"]) == {"guest_name", "guest_email"}
    assert m["fields"]["is_canceled"]["column"] == "booking_status"
    assert m["fields"]["adr"]["column"] == "avg_price_per_room"
    assert m["fields"]["market_segment"]["column"] == "market_segment_type"
    assert "guest_name" not in {v["column"] for v in m["fields"].values()}


# --------------------------------------------------------------- validate
def test_validate_rejects_mapped_pii_and_unlisted_pii(run_dir, tmp_path):
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"guest_email": ["a@example.com", "b@example.com"], "is_canceled": [0, 1],
                  "adr": [10, 20]}).to_csv(csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "dropped_pii": [],
        "fields": {"is_canceled": {"column": "is_canceled", "positive_values": [1]},
                   "adr": {"column": "guest_email"}}}))
    errors = " | ".join(validate(run_dir)["errors"])
    assert "looks like personal data" in errors
    assert "not listed in dropped_pii" in errors


def test_validate_rejects_leakage_and_missing_coding(run_dir, tmp_path):
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"is_canceled": [0, 1], "reservation_status": ["Check-Out", "Canceled"]}).to_csv(csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "dropped_pii": [],
        "fields": {"is_canceled": {"column": "is_canceled"}, "hotel": {"column": "reservation_status"}}}))
    errors = " | ".join(validate(run_dir)["errors"])
    assert "excluded as leakage" in errors


def test_outcome_column_exempt_from_status_pattern():
    """'booking_status' matches the leakage pattern 'status'; it is exempt only in its role as the outcome."""
    assert leakage_reason("booking_status")          # by name it is a leakage suspect ...
    m = suggest_mapping(["booking_status", "lead_time", "reservation_status", "status_date"])
    assert m["fields"]["is_canceled"]["column"] == "booking_status"
    assert "booking_status" not in m["excluded_leakage"]
    assert {"reservation_status", "status_date"} <= set(m["excluded_leakage"])


@pytest.mark.parametrize("outcome_col", ["booking_status", "cancellation_status"])
def test_validate_accepts_status_named_outcome(run_dir, tmp_path, outcome_col):
    # 'cancellation_status' is not a known synonym and matches the 'status' pattern: the exemption comes
    # from mapping it as the outcome, not from its name
    csv = tmp_path / "toy.csv"
    pd.DataFrame({outcome_col: ["Canceled", "Not_Canceled", "Canceled"], "lead_time": [5, 50, 200]}).to_csv(
        csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "dropped_pii": [], "excluded_leakage": {},
        "fields": {"is_canceled": {"column": outcome_col, "positive_values": ["Canceled"]},
                   "lead_time": {"column": "lead_time"}}}))
    v = validate(run_dir)
    assert v["passed"], v["errors"]
    assert v["row_rule_counts"]["outcome_positive_rows"] == 2


def test_validate_rejects_status_column_as_characteristic(run_dir, tmp_path):
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"is_canceled": [0, 1], "booking_status": ["Check-Out", "Canceled"]}).to_csv(csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "dropped_pii": [],
        "fields": {"is_canceled": {"column": "is_canceled", "positive_values": [1]},
                   "customer_type": {"column": "booking_status"}}}))
    assert not validate(run_dir)["passed"]


def test_validate_rejects_outcome_listed_as_leakage(run_dir, tmp_path):
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"booking_status": ["Canceled", "Not_Canceled"]}).to_csv(csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "dropped_pii": [], "excluded_leakage": {"booking_status": "status pattern"},
        "fields": {"is_canceled": {"column": "booking_status", "positive_values": ["Canceled"]}}}))
    assert any("also listed in excluded_leakage" in e for e in validate(run_dir)["errors"])


# ------------------------------------------------------------ report_check
CRITIC_REVIEW = ("# Critic review\n\n## Part 1: line by line\n\n| Line | Verdict |\n|---|---|\n| 12 | OK |\n\n"
                 "## Issues\n\n| ID | Severity | Where | Issue | Evidence | Suggested fix |\n|---|---|---|---|---|---|\n"
                 "| C1 | high | line 12 | rate differs | recomputed 41.7% | correct it |\n"
                 "| C2 | low | Summary | wording | - | reword |\n")


def _report_run(run_dir, body, critic_rows=None, read_first="The critic raised 2 points.", review=CRITIC_REVIEW):
    """A minimal report with every required part; critic_rows replaces the Critic review table rows."""
    run_dir.mkdir(parents=True)
    (run_dir / "overall.json").write_text(json.dumps({"overall_rate": 0.37042, "rows": 119204,
                                                      "diff": -12.34}))
    if review is not None:
        (run_dir / "critic_review.md").write_text(review)
    rows = critic_rows if critic_rows is not None else [
        "| C1 | rate differs | Summary | Accepted and fixed: corrected | none |",
        "| C2 | wording | Summary | Rejected: wording is descriptive | none |"]
    report = (f"# R\n\n**{contract.BUSINESS_QUESTION}**\n\n## Read this first\n\n{read_first}\n\n"
              f"## Findings\n\n{body}\n\n## Other columns in your data\n\nNone.\n\n"
              "## Limits\n\nMultiple comparisons apply.\n\n"
              f"## Critic review\n\n{draft_report.CRITIC_DISCLAIMER}\n\n"
              "| ID | The critic's point | Where | Response | What it means for you |\n|---|---|---|---|---|\n"
              + "\n".join(rows) + "\n")
    (run_dir / "report.md").write_text(report)
    return report_check(run_dir)


def test_report_check_passes_traceable_numbers(run_dir):
    r = _report_run(run_dir, "The rate is 37.0% on 119,204 rows; one segment is -12.3 pp. See H1 and agent-v1.")
    assert r["passed"], r


def test_report_check_catches_untraceable_number(run_dir):
    r = _report_run(run_dir, "The rate is 41.5% on 119,204 rows.")
    assert [u["number"] for u in r["untraceable_numbers"]] == ["41.5"]


def test_report_check_catches_wrong_negative(run_dir):
    r = _report_run(run_dir, "One segment is -15.0 pp.")
    assert not r["passed"]


def test_report_check_causal_language(run_dir):
    r = _report_run(run_dir, "Long lead time causes cancellations.")
    assert r["causal_phrases"]


@pytest.mark.parametrize("sentence", ["Long lead times raise cancellation.", "Special requests lower cancellations.",
                                      "Cancellation rises with lead time.", "Cancellation falls with commitment."])
def test_report_check_change_verbs_are_causal(run_dir, sentence):
    assert _report_run(run_dir, sentence)["causal_phrases"]


def test_report_check_descriptive_wording_passes(run_dir):
    r = _report_run(run_dir, "Long lead times are associated with higher cancellation. "
                             "Special requests are associated with lower cancellation. "
                             "Repeat guests have a lower cancellation rate. "
                             "The CI lower bound is above the overall rate.")
    assert not r["causal_phrases"]


def test_report_check_negated_causal_is_ok(run_dir):
    r = _report_run(run_dir, "This does not show that deposits cause cancellations.")
    assert not r["causal_phrases"]


def test_report_check_structure(run_dir):
    run_dir.mkdir(parents=True)
    (run_dir / "report.md").write_text("# R\n\n<!-- ANALYST: todo -->\n")
    r = report_check(run_dir)
    probs = " | ".join(r["structure_problems"] + r["critic_problems"])
    for part in ("business question", "Critic review", "Read this first", "multiple comparisons", "placeholder",
                 "Other columns in your data"):
        assert part in probs


def test_report_check_other_columns_must_list_every_unused_column(run_dir, tmp_path):
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"is_canceled": [0, 1], "agent": [1, 2], "room_code": ["A", "B"]}).to_csv(csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "fields": {"is_canceled": {"column": "is_canceled", "positive_values": [1]}}}))
    (run_dir / "report.md").write_text(
        f"**{contract.BUSINESS_QUESTION}**\n\n## Other columns in your data\n\n- `agent`: not analysed.\n\n"
        "## Limits\n\nmultiple comparisons\n\n## Critic review\n\nThe critic raised no issues.\n")
    probs = " | ".join(report_check(run_dir)["structure_problems"])
    assert "room_code" in probs and "'agent'" not in probs


# ------------------------------------------------- report_check: the critic's points
def test_report_check_critic_all_answered_passes(run_dir):
    r = _report_run(run_dir, "The rate is 37.0%.")
    assert r["passed"], r


def test_report_check_critic_unanswered_issue_fails(run_dir):
    r = _report_run(run_dir, "x", critic_rows=["| C1 | rate differs | Summary | Accepted and fixed: done | none |"])
    assert any("not answered" in p and "C2" in p for p in r["critic_problems"])


def test_report_check_critic_invented_id_fails(run_dir):
    r = _report_run(run_dir, "x", critic_rows=[
        "| C1 | a | b | Accepted and fixed: done | none |", "| C2 | a | b | Rejected: why | none |",
        "| C9 | a | b | Rejected: why | none |"])
    assert any("C9" in p and "not in critic_review.md" in p for p in r["critic_problems"])


def test_report_check_critic_response_must_be_one_of_three(run_dir):
    r = _report_run(run_dir, "x", critic_rows=[
        "| C1 | a | b | Accepted and fixed: done | none |", "| C2 | a | b | Noted | none |"])
    assert any("C2" in p and "do not start" in p for p in r["critic_problems"])


def test_report_check_still_uncertain_needs_read_first_and_label(run_dir):
    rows = ["| C1 | a | b | Accepted and fixed: done | none |",
            "| C2 | a | b | Still uncertain: cannot tell | check with the data owner |"]
    r = _report_run(run_dir, "The rate is 37.0%.", critic_rows=rows)
    probs = " | ".join(r["critic_problems"])
    assert "C2 is not named in '## Read this first'" in probs and "[Uncertain: C2]" in probs


def test_report_check_still_uncertain_passes_when_shown(run_dir):
    rows = ["| C1 | a | b | Accepted and fixed: done | none |",
            "| C2 | a | b | Still uncertain: cannot tell | check with the data owner |"]
    r = _report_run(run_dir, "The rate is 37.0% [Uncertain: C2].", critic_rows=rows,
                    read_first="C2: check the outcome coding before acting.")
    assert r["passed"], r


def test_report_check_critic_review_file_required(run_dir):
    r = _report_run(run_dir, "x", critic_rows=[], review=None)
    assert any("critic_review.md not found" in p for p in r["critic_problems"])


def test_report_check_disclaimer_and_read_first_required(run_dir):
    run_dir.mkdir(parents=True)
    (run_dir / "critic_review.md").write_text(CRITIC_REVIEW)
    (run_dir / "report.md").write_text("# R\n\n## Critic review\n\nAll fine.\n")
    probs = " | ".join(report_check(run_dir)["critic_problems"])
    assert "Read this first" in probs and "not by a person" in probs


def test_report_check_critic_numbers_only_in_critic_sections(run_dir):
    """41.7 is in critic_review.md: allowed in Critic review, untraceable in the findings."""
    rows = ["| C1 | the critic recomputed 41.7% | Summary | Accepted and fixed: done | none |",
            "| C2 | a | b | Rejected: why | none |"]
    r = _report_run(run_dir, "The rate is 41.7%.", critic_rows=rows)
    assert [u["number"] for u in r["untraceable_numbers"]] == ["41.7"]


# ------------------------------------------------- suggest: distinct values
def test_distinct_values_lists_short_columns_and_never_personal_data(tmp_path):
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"booking_status": ["Canceled", "Not_Canceled"] * 15,
                  "lead_time": list(range(30)),
                  "guest_email": [f"a{i}@x.com" for i in range(2)] * 15}).to_csv(csv, index=False)
    dv = contract.distinct_values(str(csv))
    assert dv["booking_status"] == ["Canceled", "Not_Canceled"]
    assert "lead_time" not in dv          # 30 values > 20
    assert "guest_email" not in dv        # personal data: never read


# ------------------------------------------------- golden: hotels.csv vs reference
@pytest.fixture(scope="module")
def golden(tmp_path_factory):
    from reference import reference
    ref = reference()
    run = tmp_path_factory.mktemp("golden") / "pytest_golden"
    run.mkdir()
    m = suggest_mapping(list(pd.read_csv(RAW, nrows=0).columns))
    m["fields"]["is_canceled"]["positive_values"] = [1]
    m["source_file"] = str(RAW)
    (run / "mapping.json").write_text(json.dumps(m))
    assert validate(run)["passed"]
    clean(run)
    seg = segments(run)
    clean(run, dedup=True)
    segments(run, dedup=True)
    yield ref, seg, run
    shutil.rmtree(ROOT / "data" / "derived" / run.name, ignore_errors=True)


def test_golden_overall(golden):
    ref, _, run = golden
    o = json.loads((run / "overall.json").read_text())
    r = ref[ref.metric == "overall"].iloc[0]
    assert o["rows"] == r.n and o["cancellations"] == r.cancellations
    assert o["overall_rate"] == pytest.approx(r.rate, abs=1e-12)


def test_golden_fixed_values(golden):
    """plan.md golden values: 0.370 on the raw 119,390 rows; 0.3707 on the 119,204 rows after filters."""
    ref, _, run = golden
    raw = ref[ref.metric == "rows_raw"].iloc[0]
    assert raw.n == 119390 and round(raw.rate, 3) == 0.370
    o = json.loads((run / "overall.json").read_text())
    assert o["rows"] == 119204 and round(o["overall_rate"], 4) == 0.3707


def test_golden_no_parking_segment(golden):
    _, seg, _ = golden
    assert not seg.characteristic.str.contains("parking").any()


def test_golden_hypotheses_and_new_segments(golden):
    _, seg, run = golden
    o = json.loads((run / "overall.json").read_text())
    assert set(o["hypotheses"]) == {"H1", "H2", "H3a", "H3b"}
    assert {"meal", "previous_bookings_not_canceled_bin"} <= set(seg.characteristic)
    # bin sizes after the filters must add up to the analysed rows
    pb = seg[seg.characteristic == "previous_bookings_not_canceled_bin"]
    assert set(pb.level) == {"0", "1", "2+"} and pb.n.sum() == o["rows"]


def test_golden_dedup(golden):
    ref, _, run = golden
    o = json.loads((run / "overall_dedup.json").read_text())
    r = ref[ref.metric == "overall_dedup"].iloc[0]
    assert o["rows"] == r.n and o["cancellations"] == r.cancellations


@pytest.mark.parametrize("metric", ["deposit_type", "lead_time_bin", "market_segment", "hotel"])
def test_golden_segments(golden, metric):
    ref, seg, _ = golden
    r = ref[(ref.metric == metric) & (ref.n >= contract.CONFIG["rare_level_min_n"])]
    s = seg[seg.characteristic == metric].set_index("level")
    assert len(r) > 0
    for _, row in r.iterrows():
        assert s.loc[row.group, "n"] == row.n, (metric, row.group)
        assert s.loc[row.group, "rate"] == pytest.approx(row.rate, abs=1e-12)


# ------------------------------------------- agent-v2: M16 to M19 (found in the smoke test)
def test_rel_path_never_shows_the_home_folder(tmp_path):
    """M16: paths in results files and the log are relative to the project, or start with ~."""
    from common import rel_path
    assert rel_path(ROOT / "data" / "derived" / "variants" / "smoke.csv") == "data/derived/variants/smoke.csv"
    assert rel_path("data/raw/hotels.csv") == "data/raw/hotels.csv"
    assert rel_path(Path.home() / "Downloads" / "export.csv") == "~/Downloads/export.csv"
    assert str(Path.home()) not in rel_path(ROOT / "results")


def test_source_path_reads_a_home_relative_path():
    from common import source_path
    assert source_path({"source_file": "~/x.csv"}) == Path.home() / "x.csv"
    assert source_path({"source_file": "data/raw/hotels.csv"}) == RAW


@pytest.mark.parametrize("r, expected", [
    ({"converged": False, "ame_pp": -67.1, "ame_ci_low_pp": float("nan"), "ame_ci_high_pp": float("nan")},
     "not estimable (model did not converge)"),
    ({"converged": False, "ame_pp": -5.0, "ame_ci_low_pp": -8.0, "ame_ci_high_pp": -2.0},
     "not estimable (model did not converge)"),         # a CI from a model that did not converge is not used
    ({"converged": True, "ame_pp": -5.0, "ame_ci_low_pp": float("nan"), "ame_ci_high_pp": float("nan")},
     "not estimable (no confidence interval)"),
    ({"converged": True, "ame_pp": -5.0, "ame_ci_low_pp": -8.0, "ame_ci_high_pp": -2.0}, "yes"),
    ({"converged": True, "ame_pp": -1.0, "ame_ci_low_pp": -3.0, "ame_ci_high_pp": 1.0}, "no (CI includes 0)"),
    ({"converged": True, "ame_pp": 4.0, "ame_ci_low_pp": 2.0, "ame_ci_high_pp": 6.0}, "reverses"),
])
def test_holds_when_adjusted(r, expected):
    """M16: the smoke run printed '-67.1 pp [+nan, +nan]; holds: no (CI includes 0)' for a model that
    did not converge. The raw difference here is negative (a low-risk segment)."""
    from model import holds_when_adjusted
    assert holds_when_adjusted(r, raw_diff=-10.0) == expected


def test_adjusted_cell_shows_no_estimate_when_not_estimable():
    r = {"status": "ok", "ame_pp": -67.1, "ame_ci_low_pp": float("nan"), "ame_ci_high_pp": float("nan"),
         "holds_when_adjusted": "not estimable (model did not converge)"}
    assert draft_report.adjusted_cell(r) == "not estimable (model did not converge)"
    ok = {**r, "ame_ci_low_pp": -8.0, "ame_ci_high_pp": -2.0, "holds_when_adjusted": "yes"}
    assert draft_report.adjusted_cell(ok) == "-67.1 pp [-8.0, -2.0]; holds: yes"


def test_fully_pooled_characteristic_is_not_analysable(run_dir, tmp_path):
    """M17: every month < 100 bookings -> one 'Other' level that is the whole file. It is not a segment,
    and not counted as tested."""
    n = 240
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"is_canceled": [i % 3 == 0 for i in range(n)],
                  "hotel": ["A", "B"] * (n // 2),
                  "arrival_date_month": [contract_months[i % 12] for i in range(n)],
                  "lead_time": list(range(n))}).astype({"is_canceled": int}).to_csv(csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "dropped_pii": [],
        "fields": {"is_canceled": {"column": "is_canceled", "positive_values": [1]},
                   "hotel": {"column": "hotel"}, "arrival_month": {"column": "arrival_date_month"},
                   "lead_time": {"column": "lead_time"}}}))
    assert validate(run_dir)["passed"]
    clean(run_dir)
    seg = segments(run_dir)
    o = json.loads((run_dir / "overall.json").read_text())
    assert "arrival_month" not in set(seg.characteristic)
    assert "pooled" in o["characteristics_not_analysable"]["arrival_month"]
    assert o["segments_tested"] == len(seg) == seg[seg.characteristic != "arrival_month"].shape[0]
    assert set(seg.characteristic) == {"hotel", "lead_time_bin"}


contract_months = ["January", "February", "March", "April", "May", "June", "July", "August",
                   "September", "October", "November", "December"]


def _fake_log(tmp_path, calls):
    """A stream-json log with an init event and one analyst tool call per (name, input) pair."""
    events = [{"type": "system", "subtype": "init", "model": "claude-opus-5-5"}]
    for i, (name, inp, result) in enumerate(calls):
        events.append({"type": "assistant", "parent_tool_use_id": None,
                       "message": {"content": [{"type": "tool_use", "id": f"t{i}", "name": name, "input": inp}]}})
        events.append({"type": "user", "parent_tool_use_id": None,
                       "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": result}]}})
    log = tmp_path / "log.jsonl"
    log.write_text("\n".join(json.dumps(e) for e in events))
    return log


@pytest.mark.parametrize("call, ok", [
    (("Bash", {"command": ".venv/bin/python src/cancel_agent/report_check.py results/x"}, "PASSED"), True),
    (("Read", {"file_path": str(ROOT / "src/cancel_agent/report_check.py")}, "1\t\"\"\"Check ..."), False),
    (("Grep", {"pattern": "CAUSAL", "path": "src/cancel_agent", "output_mode": "content"},
      "src/cancel_agent/report_check.py:41:CAUSAL = [...]"), False),
    (("Grep", {"pattern": "rare", "path": "src/cancel_agent"}, "src/cancel_agent/clean.py:126: rare"), True),
    (("Bash", {"command": ".venv/bin/python -c \"print(open('src/cancel_agent/report_check.py').read())\""},
      "..."), False),
])
def test_check_run_log_checker_not_read(tmp_path, call, ok):
    """M19: the analyst may run report_check.py but must not see its code."""
    from check_run_log import check
    run = tmp_path / "run"
    run.mkdir()
    out = check(_fake_log(tmp_path, [call]), run)
    assert out["checks"]["checker_not_read"]["passed"] is ok, out["checks"]["checker_not_read"]


# ------------------------------------------- agent-v3: M21, M22 (found in the smoke-v2 test)
@pytest.fixture
def pooled_run(run_dir, tmp_path):
    """Full pipeline on 1,000 toy rows: hotels A/B (500 each, large enough to judge) and two deposit
    types under 100 bookings (Non Refund 60, all cancelled; Refundable 40), pooled into 'Other'."""
    from pipeline import pipeline
    n = 1000
    dep = ["No Deposit"] * 900 + ["Non Refund"] * 60 + ["Refundable"] * 40
    csv = tmp_path / "toy.csv"
    pd.DataFrame({"is_canceled": [1 if dep[i] == "Non Refund" or i % 3 == 0 else 0 for i in range(n)],
                  "hotel": ["A", "B"] * (n // 2), "deposit_type": dep,
                  "lead_time": [i % 400 for i in range(n)]}).to_csv(csv, index=False)
    run_dir.mkdir(parents=True)
    (run_dir / "mapping.json").write_text(json.dumps({
        "source_file": str(csv), "dropped_pii": [],
        "fields": {"is_canceled": {"column": "is_canceled", "positive_values": [1]},
                   "hotel": {"column": "hotel"}, "deposit_type": {"column": "deposit_type"},
                   "lead_time": {"column": "lead_time"}}}))
    pipeline(run_dir)
    return run_dir


def test_segment_counts_add_up(pooled_run):
    """M21: the draft said '43 segments tested: 0 high-risk, 1 low-risk, 39 too small' (3 not flagged left out)."""
    for name in ("overall.json", "overall_dedup.json"):
        o = json.loads((pooled_run / name).read_text())
        parts = [o["segments_high_risk"], o["segments_low_risk"], o["segments_not_flagged"], o["segments_too_small"]]
        assert sum(parts) == o["segments_tested"], (name, parts)
    o = json.loads((pooled_run / "overall.json").read_text())
    assert o["segments_not_flagged"] > 0                       # the toy has judged-but-not-flagged segments
    m = re.search(r"(\d+) segments tested: (\d+) high-risk, (\d+) low-risk, (\d+) not flagged, (\d+) too small",
                  (pooled_run / "report_draft.md").read_text())
    assert m, "count sentence missing from the draft"
    tested, *parts = map(int, m.groups())
    assert sum(parts) == tested == o["segments_tested"]


def test_deposit_table_shows_levels_before_pooling(pooled_run):
    """M22: 'Other' hid that it was mostly Non Refund; each type now has its own row, with its segment."""
    dc = pd.read_csv(pooled_run / "deposit_composition.csv").set_index("deposit_type")
    assert set(dc.index) == {"No Deposit", "Non Refund", "Refundable"}
    assert dc.loc["Non Refund", "n"] == 60 and dc.loc["Non Refund", "cancel_rate"] == 1.0
    assert dc.loc["Non Refund", "segment_level"] == dc.loc["Refundable", "segment_level"] == "Other"
    assert dc.loc["No Deposit", "segment_level"] == "No Deposit"
    seg = pd.read_csv(pooled_run / "segments.csv")
    assert set(seg[seg.characteristic == "deposit_type"].level) == {"No Deposit", "Other"}   # segments still pooled
    assert "| Non Refund | Other | 60 |" in (pooled_run / "report_draft.md").read_text()


def test_no_flagged_segment_does_not_crash(pooled_run):
    """M23: with no high- or low-risk segment, adjusted.csv had no columns and the draft step crashed."""
    from model import ADJUSTED_COLUMNS
    o = json.loads((pooled_run / "overall.json").read_text())
    assert o["segments_high_risk"] == o["segments_low_risk"] == 0       # the case that crashed
    adj = pd.read_csv(pooled_run / "adjusted.csv")
    assert list(adj.columns) == ADJUSTED_COLUMNS and len(adj) == 0
    assert (pooled_run / "report_draft.md").exists()                    # the pipeline reached the draft
    shutil.copy(pooled_run / "report_draft.md", pooled_run / "report.md")
    r = report_check(pooled_run)                                         # reads adjusted.csv without crashing
    assert r["untraceable_numbers"] == []


def test_draft_with_a_not_testable_hypothesis(pooled_run):
    """M24: a missing column (here special requests) made hypotheses.csv store n as '389.0'; int() crashed."""
    hyp = pd.read_csv(pooled_run / "hypotheses.csv", keep_default_na=False)
    assert "not testable" in set(hyp.result) and "too small to judge" in set(hyp.result)
    draft = (pooled_run / "report_draft.md").read_text()
    h1 = [l for l in draft.splitlines() if l.startswith("| H1 |")]
    assert h1 and all(re.search(r"\| \d[\d,]* \| \d+\.\d%", l) for l in h1), h1   # whole bookings, not '389.0'
    assert "| H2 |" in draft and "**not testable**" in draft


# ---- agent-v4 (fixes from run A: M29-M38) ----

def test_model_merges_a_separating_control_level():
    """M35: a control level with 1 booking that never cancels stopped 21 of 23 fits converging. It is
    merged into the control's most common level, the fit converges, and the merge is listed."""
    import numpy as np
    from model import adjusted_ame
    rng = np.random.default_rng(20595)
    n = 2000
    df = pd.DataFrame({
        "hotel": rng.choice(["A", "B"], n),
        "distribution_channel": rng.choice(["TA/TO", "Direct"], n, p=[0.8, 0.2]),
    })
    df["is_canceled"] = (rng.random(n) < np.where(df["hotel"] == "A", 0.5, 0.3)).astype(int)
    df.loc[0, ["distribution_channel", "is_canceled"]] = ["Other", 0]      # n 1, 0% cancelled
    r = adjusted_ame(df, df["hotel"] == "A", "hotel")
    assert r["converged"]
    assert "distribution_channel=Other (n 1, 0.0% cancelled) into TA/TO" in r["merged_controls"]
    assert r["model"].startswith("logit; HC1")


def test_adr_labels_cover_every_value():
    """M34: adr is not a whole number, so labels must cover 50 < adr < 51."""
    x = pd.Series([0, 50, 50.5, 100, 100.2, 250])
    assert _bin(x, [0, 50, 100], integer=False).tolist() == ["0-50", "0-50", ">50-100", ">50-100", ">100", ">100"]
    assert _bin(pd.Series([7, 8]), [0, 7, 30]).tolist() == ["0-7", "8-30"]     # whole numbers unchanged


@pytest.mark.parametrize("line, mapping, flagged", [
    ("(1) 0 special requests, 47.8% cancelled, 11,517,948 at risk; this flag", {}, True),       # run A, C3
    ("(1) 0 special requests, 11,517,948 at risk (in the file's currency, assumed EUR)", {}, False),
    ("Booked revenue on cancelled bookings is 16,721,230 EUR.", {"currency": "EUR"}, False),
    ("Only 1,037 Non Refund bookings remain; compare cancellation and realised revenue.", {}, False),
    ("| 1 | lead time | 21,533 | 4,419,447 |", {}, False),                                    # tables carry the label
])
def test_report_check_money_needs_currency(line, mapping, flagged):
    from report_check import money_problems
    assert bool(money_problems(line, mapping)) == flagged


def test_report_check_not_sure_must_reach_read_this_first():
    """M36: the body's 'I am not sure' must have a line in the box at the top."""
    from report_check import not_sure_problems
    body = "## Read this first\n\nThe critic raised 0 points.\n\n## Summary\n\nI am not sure the label means it.\n"
    assert not_sure_problems(body, body)
    ok = body.replace("raised 0 points.", "raised 0 points.\n\n**Not sure:** what the label means.")
    assert not not_sure_problems(ok, ok)


def test_snapshot_is_taken_once(run_dir):
    """M29: the snapshot keeps the report the critic read and refuses to be overwritten."""
    from snapshot import snapshot
    run_dir.mkdir(parents=True)
    (run_dir / "report.md").write_text("before the critic\n")
    snapshot(run_dir)
    (run_dir / "report.md").write_text("after the fixes\n")
    with pytest.raises(SystemExit):
        snapshot(run_dir)
    assert (run_dir / "report_precritic.md").read_text() == "before the critic\n"


def test_check_run_log_strips_a_full_read():
    from check_run_log import _strip_read
    assert _strip_read("     1\tline one\n     2\tline two") == "line one\nline two"
    with pytest.raises(ValueError):
        _strip_read("     5\tpart of a file")


def test_adjusted_cell_for_a_fit_that_did_not_converge():
    r = {"status": "did not converge", "holds_when_adjusted": "not estimable (model did not converge)"}
    assert draft_report.adjusted_cell(r) == "not estimable (model did not converge)"
