#!/usr/bin/env python3
"""Corporate quote and proposal generator (one self-contained, printable HTML file per quote).

    python3 tools/quote.py --program ai-governance --company "Acme Corp" --contact "Jane Doe, Head of Privacy" \\
        --seats 12 --out quote-acme.html

Prices come from the program's checkout tiers (program.json), so a quote always matches the website and the
order form. The quote also carries the enrolment instructions the buyer needs after paying.

Pricing policy (handoff §10D: unusual pricing needs a person):
  * List price for the seat count: the quote is ready to send once the owner approves the outreach email it goes with.
  * Anything else (a discount, a custom unit price, or 50+ seats, which are "quote only"): the file is stamped
    OWNER APPROVAL NEEDED and is not sendable until it is re-generated with --owner-approved.
Nothing here sends email, creates an invoice or charges anyone.
"""
from __future__ import annotations

import argparse
import html
import os
import sys
from datetime import date, timedelta
from pathlib import Path

PLATFORM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLATFORM))
os.environ.setdefault("CERT_SIGNING_KEY", "quote-tool-only")  # the app module needs one to import; never used here

TAX_NOTE = "Sales tax is added where it applies."


def build_quote(P, company: str, contact: str, seats: int, quoted_on: date, valid_days: int = 30,
                discount_pct: float = 0.0, unit_price: int | None = None, owner_approved: bool = False,
                quote_no: str = "", brand: str = "Equality Consultation", contact_email: str = "",
                postal: str = "") -> dict:
    """Return the numbers and flags for a quote. Raises ValueError for orders the policy doesn't allow."""
    if not P.tiers:
        raise ValueError(f"{P.slug} has no seat prices in program.json; the owner sets them first.")
    min_seats = int(P.checkout.get("min_seats") or 1)
    if seats < min_seats:
        raise ValueError(f"The minimum order is {min_seats} seats.")
    list_unit = P.price_for(seats)
    reasons = []
    if seats > P.max_online_seats:
        reasons.append(f"{seats} seats is above the {P.max_online_seats}-seat price list (quote only)")
        if unit_price is None:
            raise ValueError("Orders above the price list need --unit-price (the owner's proposed price).")
    if unit_price is not None and unit_price != list_unit:
        reasons.append(f"custom unit price USD {unit_price} (list USD {list_unit})")
    if discount_pct:
        reasons.append(f"{discount_pct:g}% discount")
    unit = unit_price if unit_price is not None else list_unit
    subtotal = unit * seats
    discount = round(subtotal * discount_pct / 100)
    total = subtotal - discount
    return dict(P=P, company=company, contact=contact, seats=seats, unit=unit, list_unit=list_unit,
                subtotal=subtotal, discount=discount, discount_pct=discount_pct, total=total,
                quoted_on=quoted_on, valid_until=quoted_on + timedelta(days=valid_days),
                needs_approval=bool(reasons) and not owner_approved, reasons=reasons, owner_approved=owner_approved,
                quote_no=quote_no or f"Q-{quoted_on:%Y%m%d}-{''.join(ch for ch in company.upper() if ch.isalnum())[:6]}",
                brand=brand, contact_email=contact_email or "[contact email]", postal=postal or "[postal address]",
                min_seats=min_seats)


def money(n: int) -> str:
    return f"${n:,}"


def tier_rows(P) -> str:
    rows, tiers = [], P.tiers
    for i, (n, price) in enumerate(tiers):
        lo = max(n, int(P.checkout.get("min_seats") or 1))
        hi = tiers[i + 1][0] - 1 if i + 1 < len(tiers) else P.max_online_seats
        rows.append(f"<tr><td>{lo}–{hi}</td><td>{money(price)}</td></tr>")
    rows.append(f"<tr><td>{P.max_online_seats + 1}+</td><td>Quote</td></tr>")
    return "".join(rows)


def render(q: dict) -> str:
    P, e = q["P"], html.escape
    stamp = ""
    if q["needs_approval"]:
        stamp = (f'<div class="stamp">OWNER APPROVAL NEEDED before this quote is sent: {e("; ".join(q["reasons"]))}. '
                 "Re-generate with --owner-approved once approved.</div>")
    disc = (f'<tr><td colspan="3">Discount ({q["discount_pct"]:g}%)</td><td class="r">−{money(q["discount"])}</td></tr>'
            if q["discount"] else "")
    modules = "".join(f"<li>{e(m['title'])}</li>" for m in P.modules)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quote {e(q['quote_no'])} · {e(P.title)}</title>
<style>
  :root{{--ink:#14211d;--muted:#55635e;--line:#dbe3df;--accent:#0b6e5b;--soft:#e6f3ef;--warn:#9a5b00;--warn-soft:#fff4e0;--bg:#fff}}
  @media (prefers-color-scheme: dark){{:root{{--ink:#e8efec;--muted:#a6b4ae;--line:#2c3934;--accent:#4cc3a4;--soft:#16302a;--warn:#f0b75e;--warn-soft:#33270f;--bg:#0f1714}}}}
  *{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 Inter,system-ui,sans-serif}}
  .page{{max-width:820px;margin:0 auto;padding:28px 16px 40px}}
  .brand{{font:600 12px/1 ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}}
  h1{{font-size:28px;margin:8px 0 4px}} h2{{font-size:15px;text-transform:uppercase;letter-spacing:.04em;color:var(--accent);margin:22px 0 8px}}
  .meta{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:8px;margin:14px 0;color:var(--muted)}}
  .meta b{{display:block;color:var(--ink)}}
  table{{width:100%;border-collapse:collapse}} th,td{{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line)}}
  th{{font-size:12px;color:var(--muted);text-transform:uppercase}} .r{{text-align:right;white-space:nowrap}}
  tr.total td{{font-weight:700;font-size:16px;border-bottom:2px solid var(--ink)}}
  .stamp{{border:2px dashed var(--warn);background:var(--warn-soft);color:var(--warn);padding:10px 12px;border-radius:10px;font-weight:700;margin-bottom:14px}}
  .two{{display:grid;grid-template-columns:1fr 1fr;gap:18px}} @media (max-width:640px){{.two{{grid-template-columns:1fr}}}}
  ol,ul{{padding-left:18px;margin:0}} li{{margin:3px 0}} .small{{font-size:12.5px;color:var(--muted)}}
  @media print{{@page{{size:letter;margin:.5in}} body{{background:#fff;color:#14211d}} .stamp{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
</style></head><body><main class="page">
{stamp}
<div class="brand">{e(q['brand'])} · Compliance and technical training · Quote</div>
<h1>{e(P.title)}: team training for {e(q['company'])}</h1>
<div class="meta"><div><b>Quote</b>{e(q['quote_no'])}</div><div><b>Date</b>{q['quoted_on']:%d %B %Y}</div>
<div><b>Valid until</b>{q['valid_until']:%d %B %Y}</div><div><b>Prepared for</b>{e(q['contact'] or q['company'])}</div></div>

<h2>Price</h2>
<table><thead><tr><th>Item</th><th class="r">Seats</th><th class="r">Per seat (USD)</th><th class="r">Amount (USD)</th></tr></thead>
<tbody><tr><td>{e(P.title)}, {e(P.access_period)} access per seat</td><td class="r">{q['seats']}</td><td class="r">{money(q['unit'])}</td><td class="r">{money(q['subtotal'])}</td></tr>
{disc}<tr class="total"><td colspan="3">Total</td><td class="r">{money(q['total'])}</td></tr></tbody></table>
<p class="small">{TAX_NOTE} Pay in advance by card or invoice. Minimum order {q['min_seats']} seats.</p>

<div class="two">
<section><h2>What each learner gets</h2><ul>
<li>{P.n_modules} self-paced modules (about {P.total_hours} hours) with graded quizzes and a final assessment (pass mark {P.pass_pct}%)</li>
<li>Practice sets, a timed simulation of the final, and a personal weak-area study plan</li>
<li>A Certificate of Completion with an ID anyone can verify online</li>
<li>Reusable templates and a sourced glossary</li></ul>
<h2>What your administrator gets</h2><ul>
<li>A dashboard to add people, send sign-in links and track progress</li>
<li>A printable completion report and CSV for your training records</li></ul></section>
<section><h2>Modules</h2><ol>{modules}</ol>
<h2>List prices</h2><table><thead><tr><th>Seats</th><th>Per seat (USD)</th></tr></thead><tbody>{tier_rows(P)}</tbody></table></section>
</div>

<h2>Key terms</h2><ul>
<li>Seats can be assigned at any time during the {e(P.access_period)} order term; unused seats expire at the end of it.</li>
<li>Full refund of a seat within 14 days if no more than 2 modules are done and the final assessment has not been attempted.</li>
<li>The order is governed by our Training Services Agreement and Order Form, and our Data Processing Agreement where personal data of your staff is processed. We send them with the order.</li></ul>

<h2>How to enrol your team</h2><ol>
<li>Reply to accept this quote. We send the Order Form and the invoice (or a card payment link).</li>
<li>Once payment is received, your administrator gets a sign-in link to the company dashboard.</li>
<li>Add learners one by one or paste a list (name and email). Each person gets their own sign-in link.</li>
<li>Learners study at their own pace. Your dashboard and completion report update as they finish.</li></ol>

<p class="small" style="margin-top:22px">The course awards a Certificate of Completion. It is not a professional certification or accreditation, and completing it does not by itself show that an organisation complies with any law or standard.
<br>{e(q['brand'])} · {e(q['contact_email'])} · {e(q['postal'])}</p>
</main></body></html>
"""


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--program", required=True)
    ap.add_argument("--company", required=True)
    ap.add_argument("--contact", default="", help='e.g. "Jane Doe, Head of Privacy" (business contact only)')
    ap.add_argument("--seats", type=int, required=True)
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--valid-days", type=int, default=30)
    ap.add_argument("--discount-pct", type=float, default=0.0)
    ap.add_argument("--unit-price", type=int, help="custom per-seat price (needs owner approval)")
    ap.add_argument("--owner-approved", action="store_true", help="only after the owner approved this exact quote")
    ap.add_argument("--quote-no", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args(argv)
    from app import main
    P = main.prog(a.program)
    try:
        q = build_quote(P, a.company, a.contact, a.seats, date.fromisoformat(a.date), a.valid_days, a.discount_pct,
                        a.unit_price, a.owner_approved, a.quote_no, main.BRAND,
                        os.environ.get("CONTACT_EMAIL", ""), main.POSTAL_ADDRESS)
    except ValueError as err:
        raise SystemExit(str(err))
    out = Path(a.out or f"quote-{q['quote_no']}.html")
    out.write_text(render(q), encoding="utf-8")
    print(f"Wrote {out}: {q['seats']} seats x {money(q['unit'])} = {money(q['total'])}"
          + (" · OWNER APPROVAL NEEDED: " + "; ".join(q["reasons"]) if q["needs_approval"] else ""))


if __name__ == "__main__":
    cli()
