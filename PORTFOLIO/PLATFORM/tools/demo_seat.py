#!/usr/bin/env python3
"""Free review seats for prospects, and a sample completion report for sales.

Create a review seat (run on the server, or locally against a copy of the database):

    DB_PATH=/data/platform.db BASE_URL=https://learn.example.com \\
    python3 tools/demo_seat.py create --company "Acme Corp" --admin-email it@acme.com \\
        --learner "Jane Doe <jane@acme.com>" --program ai-governance

  This makes a company named "Acme Corp (review)" with one seat in the program, enrols the learner,
  and prints the admin's and learner's sign-in links. It sends NO email: you send the links yourself,
  in an email the owner has approved. The learner has the real course and gets a real Certificate of
  Completion if they pass. Remove seats or the company in the owner console when the review ends.

Make the sample report (needs no database; nothing is written to the live one):

    python3 tools/demo_seat.py sample --program ai-governance --out sample-report.html

  Builds a fictional company in a throwaway database, runs it through the real report code and
  saves a self-contained HTML file (styles inlined), clearly marked SAMPLE, to send or print.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

PLATFORM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLATFORM))

# Fictional people for the sample: (name, modules passed, final score or None, signed in)
SAMPLE_TEAM = [
    ("Amara Okafor", 8, 0.90, True), ("Ben Castillo", 8, 0.85, True), ("Chloe Martin", 8, 0.80, True),
    ("Daniel Weiss", 8, 0.95, True), ("Elena Petrova", 8, 0.75, True), ("Farid Haddad", 5, None, True),
    ("Grace Liu", 3, None, True), ("Hugo Brandt", 0, None, True), ("Isla Novak", 0, None, False),
]


def _main():
    from app import main  # imported late so DB_PATH / BASE_URL from the command line apply
    return main


def parse_person(text: str) -> tuple[str, str]:
    m = re.match(r"^\s*(.+?)\s*<([^<>\s]+@[^<>\s]+)>\s*$", text)
    if not m:
        raise SystemExit(f'--learner must look like "Full Name <email@company.com>", got: {text!r}')
    return m.group(1), m.group(2)


def create(args) -> dict:
    main = _main()
    P = main.prog(args.program)
    con = main.db()
    name = args.company.strip()
    if not name.endswith("(review)"):
        name += " (review)"
    if con.execute("SELECT 1 FROM companies WHERE name=?", (name,)).fetchone():
        raise SystemExit(f"{name!r} already exists. Use the owner console to manage it.")

    class NoEmail:  # create_company queues the admin invite as a background task; we never run it
        def add_task(self, *a, **k):
            pass

    co = main.create_company(con, NoEmail(), name, args.admin_email, P, args.seats, actor="owner:demo_seat")
    out = dict(company=name, program=P.title, seats=args.seats,
               admin_link=f"{main.base_url()}/login/{co['admin_token']}", learners=[])
    for person in args.learner or []:
        lname, email = parse_person(person)
        row = main._enroll(con, co, lname, email, P)
        if not row:
            raise SystemExit(f"Could not enrol {person!r} (invalid or already enrolled).")
        out["learners"].append(dict(name=lname, email=email, link=f"{main.base_url()}/login/{row['token']}"))
    main.audit(con, "owner:demo_seat", "review_seat", f"{name} {P.slug} learners={len(out['learners'])}")
    con.commit()
    return out


def sample(args) -> Path:
    tmp = tempfile.mkdtemp(prefix="sample-report-")
    os.environ["DB_PATH"] = str(Path(tmp) / "sample.db")
    os.environ.setdefault("CERT_SIGNING_KEY", "sample-report-only")  # sample certificates are never verifiable
    os.environ.setdefault("BASE_URL", "https://learn.equalityconsultation.com")
    main = _main()
    from app import certificates as certs
    P = main.prog(args.program)
    con = main.db()

    class NoEmail:
        def add_task(self, *a, **k):
            pass

    co = main.create_company(con, NoEmail(), args.company, "admin@example.com", P, args.seats, actor="sample")
    start = date.fromisoformat(args.date) - timedelta(days=40)
    for i, (lname, mods, final, signed_in) in enumerate(SAMPLE_TEAM):
        email = lname.lower().replace(" ", ".") + "@example.com"
        row = main._enroll(con, co, lname, email, P)
        day = (start + timedelta(days=i * 3)).isoformat()
        if signed_in:
            con.execute("UPDATE learners SET first_login_at=? WHERE id=?", (day, row["id"]))
        for n in range(1, mods + 1):
            con.execute("INSERT INTO module_results VALUES (?,?,?,?,?,?)", (row["id"], P.slug, n, 0.9, 1, day))
        if final is not None:
            con.execute("INSERT INTO final_attempts(learner_id, program, items, score, passed, started_at, submitted_at) "
                        "VALUES (?,?,?,?,?,?,?)", (row["id"], P.slug, "[]", final, 1, day, day))
            issued = (start + timedelta(days=i * 3 + 14)).isoformat()
            c = certs.issue(lname, code=P.code, title=P.title, version=P.version, issued_on=issued,
                            min_score=P.pass_mark, modules_required=P.n_modules, final_score=final,
                            modules_passed=mods, identity_confirmed=True, seat_active=True)
            payload = {k: getattr(c, k) for k in ("cert_id", "learner_name", "product", "course_title",
                                                  "course_version", "issued_on", "statement")}
            con.execute("INSERT INTO certificates VALUES (?,?,?,?,?,?,NULL)",
                        (c.cert_id, row["id"], P.slug, json.dumps(payload), c.signature, issued + "T12:00:00+00:00"))
    con.commit()
    cp = next(x for x in main.company_programs(con, co["id"]) if x["program"] == P.slug)
    ctx = main.completion_report_ctx(con, co, cp, P)
    ctx["generated"] = args.date
    html = main.templates.env.get_template("report.html").render(**ctx, sample=True)
    css = (PLATFORM / "app" / "static" / "app.css").read_text()
    html = re.sub(r'<link rel="stylesheet" href="[^"]*app\.css[^"]*">', lambda _: f"<style>{css}</style>", html)
    html = re.sub(r'<script src="[^"]*app\.js[^"]*" defer></script>', "", html)
    out = Path(args.out)
    out.write_text(html)
    return out


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create", help="create a free review seat and print sign-in links (sends no email)")
    c.add_argument("--company", required=True)
    c.add_argument("--admin-email", required=True)
    c.add_argument("--learner", action="append", help='"Full Name <email>"; repeat for more than one')
    c.add_argument("--program", required=True)
    c.add_argument("--seats", type=int, default=1)
    s = sub.add_parser("sample", help="write a self-contained sample completion report (fictional data)")
    s.add_argument("--program", required=True)
    s.add_argument("--company", default="Northwind Analytics (sample)")
    s.add_argument("--seats", type=int, default=10)
    s.add_argument("--date", default=date.today().isoformat(), help="report date, YYYY-MM-DD")
    s.add_argument("--out", default="sample-report.html")
    args = ap.parse_args(argv)
    if args.cmd == "create":
        if args.seats < max(1, len(args.learner or [])):
            raise SystemExit("--seats must cover every --learner")
        r = create(args)
        print(f"Review seat: {r['company']} · {r['program']} · {r['seats']} seat(s). No email was sent.")
        print(f"  Admin dashboard: {r['admin_link']}")
        for lr in r["learners"]:
            print(f"  {lr['name']} <{lr['email']}>: {lr['link']}")
        print("Each link signs the person straight in: send it only to them.")
    else:
        print(f"Wrote {sample(args)}")


if __name__ == "__main__":
    cli()
