"""Shared helpers: run paths, mapping, hashing, Wilson interval, logging."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def run_paths(run_dir: str | Path) -> dict[str, Path]:
    run = Path(run_dir)
    if not run.is_absolute():
        run = ROOT / run
    derived = ROOT / "data" / "derived" / run.name
    derived.mkdir(parents=True, exist_ok=True)
    run.mkdir(parents=True, exist_ok=True)
    return {"run": run, "derived": derived}


def load_mapping(run: Path) -> dict:
    path = run / "mapping.json"
    if not path.exists():
        raise SystemExit(f"STOP: {path} not found. The analyst must write mapping.json first.")
    return json.loads(path.read_text())


def source_path(mapping: dict) -> Path:
    p = Path(mapping["source_file"]).expanduser()
    return p if p.is_absolute() else ROOT / p


def rel_path(p: str | Path) -> str:
    """A path as stored in results files and printed to the log: relative to the project root, or with
    the home folder written as ~ when it is outside the project. Never the full home path (M16)."""
    p = Path(p).expanduser()
    p = p.resolve() if p.is_absolute() else (ROOT / p).resolve()
    try:
        return str(p.relative_to(ROOT.resolve()))
    except ValueError:
        try:
            return str(Path("~") / p.relative_to(Path.home().resolve()))
        except ValueError:
            return str(p)


def unused_columns(mapping: dict) -> list[str]:
    """Columns of the source file that are neither mapped nor excluded with a reason (header only)."""
    import pandas as pd
    header = list(pd.read_csv(source_path(mapping), nrows=0).columns)
    accounted = {spec["column"] for spec in mapping.get("fields", {}).values()}
    accounted |= set(mapping.get("dropped_pii", []))
    accounted |= set(mapping.get("excluded_leakage", {})) | set(mapping.get("excluded_post_booking", {}))
    return [c for c in header if c not in accounted]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wilson(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (float("nan"), float("nan"))
    z = {0.90: 1.6448536269514722, 0.95: 1.959963984540054, 0.99: 2.5758293035489004}[level]
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    # exact ends at k = 0 and k = n: floating point gave lo = 5.4e-20 > p = 0 for parking 1+ (0 of 7,409)
    # and hi = 0.9999999999999999 < p = 1, i.e. an interval not containing p (see M5)
    lo = 0.0 if k == 0 else max(0.0, centre - half)
    hi = 1.0 if k == n else min(1.0, centre + half)
    return (lo, hi)


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, default=str))


class StepLog:
    """Prints each step and keeps it, so row counts end up in a results file."""

    def __init__(self):
        self.lines: list[dict] = []

    def __call__(self, step: str, rows_before: int, rows_after: int, reason: str):
        removed = rows_before - rows_after
        msg = f"[{step}] {rows_before:,} -> {rows_after:,} rows (removed {removed:,}): {reason}"
        print(msg)
        self.lines.append({"step": step, "rows_before": rows_before, "rows_after": rows_after,
                           "removed": removed, "reason": reason})
