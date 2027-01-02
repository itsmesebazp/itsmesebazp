#!/usr/bin/env python3
"""Evidence-based lead scoring for corporate prospects.

Points are awarded ONLY for evidence rows (signal + source_url). No evidence => no points.
This enforces the handoff rule "do not invent purchase intent".

    python3 tools/lead_scoring.py demo                         # FICTIONAL sample data
    python3 tools/lead_scoring.py score data/prospects.json    # real prospect file (public evidence only)
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

SCHEMA = Path(__file__).resolve().parent.parent / "data" / "crm_schema.sql"

# Signal weights (ASSUMPTIONS, recalibrate after 50 closed opportunities using win/loss data)
SIGNAL_POINTS = {
    "job_posting_ai_governance": 25,
    "job_posting_privacy_ai": 15,
    "consequential_decision_ai": 20,
    "colorado_or_nyc_exposure": 15,
    "eu_market_presence": 10,
    "iso42001_pursuit": 20,
    "ai_product_launch": 10,
    "recent_funding_or_expansion": 8,
    "existing_privacy_program": 8,
    "public_procurement_notice": 25,
    "inbound_interest": 30,
}
INDUSTRY_POINTS = {"hr_tech": 12, "fintech": 12, "insurtech": 12, "health_tech": 8, "saas": 8,
                   "public_sector": 6, "consulting": 4}
SIZE_POINTS = {"1-99": 2, "100-499": 10, "500-1999": 12, "2000+": 6}  # owner 2026-12-04: mid-market first; large companies later
HOT, WARM = 60, 30
STALE_DAYS = 180


def score_account(con: sqlite3.Connection, account_id: int, today: str) -> tuple[int, str, list[str]]:
    acc = con.execute("SELECT industry, employee_band FROM accounts WHERE account_id=?", (account_id,)).fetchone()
    reasons: list[str] = []
    pts = 0
    if acc:
        ip = INDUSTRY_POINTS.get(acc[0] or "", 0)
        sp = SIZE_POINTS.get(acc[1] or "", 0)
        if ip:
            reasons.append(f"industry {acc[0]} +{ip}")
        if sp:
            reasons.append(f"size {acc[1]} +{sp}")
        pts += ip + sp
    seen = set()
    for signal, detail, url, observed in con.execute(
            "SELECT signal, detail, source_url, observed_at FROM evidence WHERE account_id=? "
            "AND julianday(?) - julianday(observed_at) <= ?", (account_id, today, STALE_DAYS)):
        if signal in seen or not url:
            continue  # one award per signal type; evidence must have a source
        seen.add(signal)
        p = SIGNAL_POINTS[signal]
        pts += p
        reasons.append(f"{signal} +{p} ({url})")
    # Fit alone cannot make a lead HOT: require at least one need signal
    need_signals = seen & {"job_posting_ai_governance", "iso42001_pursuit", "public_procurement_notice",
                           "inbound_interest", "consequential_decision_ai"}
    tier = "HOT" if pts >= HOT and need_signals else "WARM" if pts >= WARM else "COLD"
    return pts, tier, reasons


def score_all(con: sqlite3.Connection, today: str) -> list[tuple]:
    out = []
    for (aid, name) in con.execute("SELECT account_id, company_name FROM accounts WHERE do_not_contact=0").fetchall():
        pts, tier, reasons = score_account(con, aid, today)
        con.execute("UPDATE accounts SET lead_score=?, lead_tier=? WHERE account_id=?", (pts, tier, aid))
        out.append((name, pts, tier, reasons))
    con.commit()
    return sorted(out, key=lambda r: -r[1])


def demo() -> None:
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA.read_text())
    # FICTIONAL companies (example.com domains), for testing only.
    rows = [
        (1, "Example HR Analytics Inc", "https://hr.example.com", "hr_tech", "500-1999", "https://hr.example.com/about"),
        (2, "Sample Lending Co", "https://lend.example.com", "fintech", "100-499", "https://lend.example.com"),
        (3, "Demo Bakery LLC", "https://bakery.example.com", "food", "1-99", "https://bakery.example.com"),
    ]
    for aid, n, w, ind, band, src in rows:
        con.execute("INSERT INTO accounts(account_id, company_name, website, industry, employee_band, source_url, "
                    "discovered_at, discovered_by) VALUES (?,?,?,?,?,?,?,?)",
                    (aid, n, w, ind, band, src, "2026-11-20", "manual"))
    ev = [
        (1, "job_posting_ai_governance", "Posting: 'AI Governance Manager'", "https://hr.example.com/careers/123", "2026-11-15"),
        (1, "consequential_decision_ai", "Product ranks job candidates", "https://hr.example.com/product", "2026-11-15"),
        (1, "colorado_or_nyc_exposure", "Customers listed in NYC", "https://hr.example.com/customers", "2026-11-15"),
        (2, "eu_market_presence", "EU office announced", "https://lend.example.com/news/eu", "2026-10-01"),
        (2, "existing_privacy_program", "Privacy page names a DPO", "https://lend.example.com/privacy", "2026-10-01"),
    ]
    con.executemany("INSERT INTO evidence(account_id, signal, detail, source_url, observed_at) VALUES (?,?,?,?,?)", ev)
    for name, pts, tier, reasons in score_all(con, "2026-12-02"):
        print(f"{tier:5} {pts:3}  {name}")
        for r in reasons:
            print(f"           - {r}")


def score_file(path: str) -> None:
    import json
    data = json.loads(Path(path).read_text())
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA.read_text())
    day = data["observed_at"]
    for i, a in enumerate(data["accounts"], 1):
        con.execute("INSERT INTO accounts(account_id, company_name, website, industry, employee_band, source_url, "
                    "discovered_at, discovered_by) VALUES (?,?,?,?,?,?,?,?)",
                    (i, a["name"], a["website"], a["industry"], a["band"], a["evidence"][0][2], day, "manual"))
        con.executemany("INSERT INTO evidence(account_id, signal, detail, source_url, observed_at) VALUES (?,?,?,?,?)",
                        [(i, sig, det, url, day) for sig, det, url in a["evidence"]])
    route = {a["name"]: a.get("route", "seats") for a in data["accounts"]}
    for name, pts, tier, reasons in score_all(con, day):
        print(f"{tier:5} {pts:3}  {name}  [{route[name]}]")
        for r in reasons:
            print(f"           - {r.split(' (http')[0]}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo()
    elif len(sys.argv) > 2 and sys.argv[1] == "score":
        score_file(sys.argv[2])
    else:
        print(__doc__)
