#!/usr/bin/env python3
"""Customer-acquisition dashboard (handoff §11) for one business, as a self-contained HTML page.

    python3 tools/acquisition_dashboard.py --business ../01_DPCERT_RESPONSIBLE_AI \\
        --out ../01_DPCERT_RESPONSIBLE_AI/reports/ACQUISITION_DASHBOARD.html [--db /data/platform.db]

Reads, from the business folder:
  data/prospects.json  verified accounts with public evidence, scored by tools/lead_scoring.py (no evidence, no points)
  data/pipeline.json   one row per account: stage, outreach sent, reply, meeting, proposal, won; plus spend and events
and, with --db, paid orders from the platform database (revenue, repeat purchases).
Every metric is computed from those files. A metric with no data shows "n/a", never an estimate.
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import sqlite3
from datetime import date
from pathlib import Path

STAGES = ["01_discovered", "02_qualified", "03_contact_verified", "04_outreach_prepared", "05_outreach_sent",
          "06_responded", "07_needs_identified", "08_proposal_sent", "09_proposal_accepted", "10_paid",
          "11_enrolled", "12_completed", "13_followup_upsell"]
STAGE_LABELS = {s: s[3:].replace("_", " ").capitalize() for s in STAGES}


def _scores(business: Path) -> dict:
    """{account name: (points, tier)} using the business's own lead_scoring.py."""
    spec = importlib.util.spec_from_file_location("lead_scoring", business / "tools" / "lead_scoring.py")
    ls = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ls)
    data = json.loads((business / "data" / "prospects.json").read_text())
    con = sqlite3.connect(":memory:")
    con.executescript(ls.SCHEMA.read_text())
    day = data.get("observed_at", date.today().isoformat())
    for i, a in enumerate(data["accounts"], 1):
        con.execute("INSERT INTO accounts(account_id, company_name, website, industry, employee_band, source_url, "
                    "discovered_at, discovered_by) VALUES (?,?,?,?,?,?,?,?)",
                    (i, a["name"], a.get("website"), a.get("industry"), a.get("band"), a.get("website") or "manual",
                     day, "manual"))
        for sig, detail, url in a.get("evidence", []):
            con.execute("INSERT INTO evidence(account_id, signal, detail, source_url, observed_at) VALUES (?,?,?,?,?)",
                        (i, sig, detail, url, day))
    return {name: (pts, tier) for name, pts, tier, _ in ls.score_all(con, day)}


def _orders(db: Path | None) -> list[dict]:
    if not db or not Path(db).exists():
        return []
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute("SELECT * FROM orders WHERE status='paid'")]
    except sqlite3.OperationalError:
        return []


def metrics(business: Path, db: Path | None = None) -> dict:
    pipe = json.loads((business / "data" / "pipeline.json").read_text())
    scores = _scores(business)
    accts = pipe["accounts"]
    idx = lambda s: STAGES.index(s) if s in STAGES else -1
    reached = lambda s: sum(1 for a in accts if idx(a["stage"]) >= idx(s))
    sent = sum(1 for a in accts if a.get("outreach_sent"))
    replies = sum(1 for a in accts if a.get("replied"))
    meetings = sum(1 for a in accts if a.get("meeting"))
    proposals = sum(1 for a in accts if a.get("proposal_usd"))
    won = [a for a in accts if a.get("won_usd")]
    spend = sum(s["usd"] for s in pipe.get("spend", []))
    orders = _orders(db)
    rev_by_customer = {}
    for o in orders:
        rev_by_customer.setdefault(o["admin_email"].lower(), []).append(o["amount_cents"] / 100)
    for a in won:
        rev_by_customer.setdefault(a["name"], []).append(a["won_usd"])
    customers = len(rev_by_customer)
    revenue = sum(sum(v) for v in rev_by_customer.values())
    repeat = sum(1 for v in rev_by_customer.values() if len(v) > 1)
    na = None
    rate = lambda a, b: round(a / b * 100) if b else na
    per = lambda a, b: round(a / b) if b else na
    leads = len(scores)
    qualified = sum(1 for p, t in scores.values() if t in ("HOT", "WARM"))
    avg_rev = per(revenue, customers)
    return dict(
        as_of=pipe.get("as_of", ""), business=business.name,
        kpis=[("Leads discovered", leads), ("Qualified (HOT or WARM)", qualified),
              ("HOT", sum(1 for p, t in scores.values() if t == "HOT")), ("Outreach sent", sent),
              ("Response rate", None if not sent else f"{rate(replies, sent)}%"), ("Meetings booked", meetings),
              ("Proposals sent", proposals), ("Conversion (won / sent)", None if not sent else f"{rate(len(won), sent)}%"),
              ("Acquisition spend", f"${spend:,.0f}"), ("Cost per lead", None if not spend else f"${per(spend, leads):,}"),
              ("Customer acquisition cost", None if not (spend and customers) else f"${per(spend, customers):,}"),
              ("Customers", customers), ("Revenue", f"${revenue:,.0f}"),
              ("Revenue per customer", None if avg_rev is None else f"${avg_rev:,}"),
              ("Repeat purchase rate", None if not customers else f"{rate(repeat, customers)}%"),
              ("Customer lifetime value", None)],
        funnel=[(STAGE_LABELS[s], reached(s)) for s in STAGES],
        accounts=sorted(({**a, "score": scores.get(a["name"], (None, "–"))[0], "tier": scores.get(a["name"], (None, "–"))[1]}
                         for a in accts), key=lambda a: (-idx(a["stage"]), -(a["score"] or 0))),
        events=pipe.get("events", []),
        ltv_note=("Lifetime value needs at least one renewal cycle (12 months) of real data; shown as n/a until then. "
                  "Until then use revenue per customer as the floor."),
    )


def render(m: dict) -> str:
    e = html.escape
    kpis = "".join(f'<div class="kpi"><div class="k">{e(k)}</div><div class="v">{e(str(v)) if v is not None else "n/a"}</div></div>'
                   for k, v in m["kpis"])
    top = max((n for _, n in m["funnel"]), default=1) or 1
    funnel = "".join(f'<tr><td>{e(lbl)}</td><td class="r mono">{n}</td><td style="width:50%"><div class="bar"><i style="width:{n / top * 100:.0f}%"></i></div></td></tr>'
                     for lbl, n in m["funnel"])
    rows = "".join(f'<tr><td><b>{e(a["name"])}</b></td><td>{e(a["tier"])} {a["score"] if a["score"] is not None else ""}</td>'
                   f'<td>{e(STAGE_LABELS.get(a["stage"], a["stage"]))}</td><td>{e(a.get("note", ""))}</td><td class="mono">{e(a.get("updated", ""))}</td></tr>'
                   for a in m["accounts"])
    events = "".join(f"<li><span class='mono'>{e(ev['date'])}</span> {e(ev['detail'])}</li>" for ev in m["events"][-10:][::-1])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Acquisition dashboard</title>
<style>
 :root{{--ink:#14211d;--muted:#55635e;--line:#dbe3df;--accent:#0b6e5b;--soft:#e6f3ef;--bg:#fff;--card:#f7faf8}}
 @media (prefers-color-scheme: dark){{:root{{--ink:#e8efec;--muted:#a6b4ae;--line:#2c3934;--accent:#4cc3a4;--soft:#16302a;--bg:#0f1714;--card:#14201c}}}}
 *{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,system-ui,sans-serif}}
 .page{{max-width:1080px;margin:0 auto;padding:28px 16px 48px}} h1{{margin:4px 0}} h2{{font-size:17px;margin:26px 0 10px}}
 .eyebrow{{font:600 12px ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}}
 .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}}
 .kpi{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}} .kpi .k{{font-size:12.5px;color:var(--muted)}} .kpi .v{{font-size:22px;font-weight:700;margin-top:2px}}
 table{{width:100%;border-collapse:collapse}} th,td{{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}}
 th{{font-size:12px;color:var(--muted);text-transform:uppercase}} .r{{text-align:right}} .mono{{font-family:ui-monospace,monospace;font-size:12.5px}}
 .bar{{height:10px;background:var(--line);border-radius:99px;overflow:hidden}} .bar i{{display:block;height:100%;background:var(--accent)}}
 .wrap{{overflow-x:auto}} .muted{{color:var(--muted)}}
</style></head><body><main class="page">
<div class="eyebrow">{e(m['business'])} · as of {e(m['as_of'])}</div>
<h1>Customer acquisition dashboard</h1>
<p class="muted">Computed from data/prospects.json, data/pipeline.json and paid platform orders. "n/a" means there is no data yet; nothing here is estimated.</p>
<div class="kpis">{kpis}</div>
<p class="muted" style="font-size:13px">{e(m['ltv_note'])}</p>
<h2>Pipeline funnel (accounts that reached each stage)</h2>
<div class="wrap"><table><tbody>{funnel}</tbody></table></div>
<h2>Accounts</h2>
<div class="wrap"><table><thead><tr><th>Account</th><th>Tier · score</th><th>Stage</th><th>Next step / note</th><th>Updated</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Recent activity</h2><ul>{events or '<li class="muted">None yet.</li>'}</ul>
</main></body></html>"""


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--business", required=True, help="business folder, e.g. ../01_DPCERT_RESPONSIBLE_AI")
    ap.add_argument("--db", help="platform database, for paid orders (optional)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    m = metrics(Path(a.business), Path(a.db) if a.db else None)
    Path(a.out).write_text(render(m), encoding="utf-8")
    for k, v in m["kpis"]:
        print(f"  {k:<28} {v if v is not None else 'n/a'}")
    print(f"Wrote {a.out}")


if __name__ == "__main__":
    cli()
