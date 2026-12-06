"""Keep a copy of the report exactly as the critic will read it (M29).

    .venv/bin/python src/cancel_agent/snapshot.py <run_dir>

Copies <run_dir>/report.md to <run_dir>/report_precritic.md and prints its SHA-256. Run it right
before calling the critic. It refuses to overwrite an existing snapshot, so the copy always shows
what the critic audited, not a later version.
"""
from __future__ import annotations

import shutil
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import rel_path, run_paths, sha256  # noqa: E402


def snapshot(run_dir) -> str:
    run = run_paths(run_dir)["run"]
    src, dst = run / "report.md", run / "report_precritic.md"
    if not src.exists():
        raise SystemExit(f"STOP: {rel_path(src)} not found")
    if dst.exists():
        raise SystemExit(f"STOP: {rel_path(dst)} already exists; the snapshot is taken once, before the critic")
    shutil.copyfile(src, dst)
    digest = sha256(dst)
    print(f"wrote {rel_path(dst)} (sha256 {digest[:12]}...): the report as the critic will read it")
    return digest


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: snapshot.py <run_dir>")
    snapshot(sys.argv[1])
