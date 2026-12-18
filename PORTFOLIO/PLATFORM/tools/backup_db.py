#!/usr/bin/env python3
"""Make a consistent copy of the platform database and prune old copies.

    python3 tools/backup_db.py --db /data/platform.db --out /data/backups --keep-days 30

Uses SQLite's online backup API, so it is safe while the app is running. Copies are named
platform-YYYYMMDD-HHMMSS.db. Copy the out folder off the server too (a backup on the same disk
does not survive losing that disk). Certificates must stay verifiable for years: never prune the
only copy, and keep CERT_SIGNING_KEY stored separately and safely.
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path


def backup(db: Path, out: Path, keep_days: int) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"platform-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.db"
    src, dst = sqlite3.connect(db), sqlite3.connect(dest)
    with dst:
        src.backup(dst)
    src.close(), dst.close()
    if sqlite3.connect(dest).execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        raise SystemExit(f"backup {dest} failed integrity check")
    cutoff = time.time() - keep_days * 86400
    copies = sorted(out.glob("platform-*.db"))
    for f in copies[:-1]:  # always keep the newest
        if f.stat().st_mtime < cutoff:
            f.unlink()
    return dest


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=os.environ.get("DB_PATH", "/data/platform.db"))
    ap.add_argument("--out", default="/data/backups")
    ap.add_argument("--keep-days", type=int, default=30)
    a = ap.parse_args()
    print(backup(Path(a.db), Path(a.out), a.keep_days))
