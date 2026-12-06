# Extra audit: on the final report, not the critic's input

This folder is **not** the separate-session audit of run A. It is an extra, kept and labelled as such (M29).

- **What it audited:** a copy of `results/hotels-20261206-0938/`, without the first critic's files. Its `report.md` is the **final** report, which already contains the analyst's answers to the first critic's points C1–C7, and the folder also holds `report_check.json`. The first critic saw neither of these.
- **Why it exists:** Claude launched it without asking Lina, after noticing that the report as the first critic saw it had not been kept. Claude described this as "the only option" instead of raising it first (M29).
- **Log:** `logs/runs/hotels-v3-critic2.jsonl`. The folder keeps its original name because the log refers to it.
- **The audit of record:** `results/hotels-20261206-0938-critic2-precritic/`. It audits the report the first critic read, rebuilt from the run log by `tests/rebuild_precritic.py`.
