#!/usr/bin/env python3
"""Automated reminders (handoff §10E): learner nudges and a monthly summary for each company admin.

Run once a day on the server (Railway cron or any scheduler):

    DB_PATH=/data/platform.db BASE_URL=https://learn.example.com python3 tools/reminders.py          # dry run
    DB_PATH=/data/platform.db BASE_URL=https://learn.example.com python3 tools/reminders.py --send   # send

What it sends (service messages about a course the organisation bought; no marketing):
  * start:     enrolled 7+ days ago and never signed in. Once.
  * continue:  started, not finished, no activity for 21+ days. At most every 30 days.
  * admin digest: on or after the 1st of each month, one summary per company and program (progress,
    refreshes due in the next 60 days), skipped when the company has no learners.
Each learner gets at most MAX_NUDGES reminders in total. Everything goes through app.mailer, so with no email
provider configured the messages are only logged to the outbox table. Idempotent: run it as often as you like.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

PLATFORM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLATFORM))

START_AFTER_DAYS = 7
CONTINUE_AFTER_DAYS = 21
CONTINUE_EVERY_DAYS = 30
MAX_NUDGES = 3
REFRESH_WINDOW_DAYS = 60


def _days_ago(iso: str | None, today: datetime) -> float:
    if not iso:
        return float("inf")
    t = datetime.fromisoformat(iso if "T" in iso else iso + "T00:00:00+00:00")
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (today - t).total_seconds() / 86400


def last_activity(con, lid, slug):
    rows = [con.execute(q, (lid, slug)).fetchone()[0] for q in (
        "SELECT MAX(at) FROM module_results WHERE learner_id=? AND program=?",
        "SELECT MAX(submitted_at) FROM practice_attempts WHERE learner_id=? AND program=?",
        "SELECT MAX(submitted_at) FROM final_attempts WHERE learner_id=? AND program=?")]
    first = con.execute("SELECT first_login_at FROM learners WHERE id=?", (lid,)).fetchone()[0]
    return max([r for r in rows + [first] if r], default=None)


def plan(main, today: datetime) -> list[dict]:
    """Every reminder due now, as dicts with to/kind/ref/subject/template/ctx. Pure apart from reading the DB."""
    con = main.db()
    out = []
    sent = lambda kind, ref: con.execute("SELECT MAX(at) FROM outbox WHERE kind=? AND ref=?", (kind, ref)).fetchone()[0]
    for e in con.execute("SELECT l.*, e.program, e.created_at enrolled_at, c.name company FROM learners l "
                         "JOIN enrollments e ON e.learner_id=l.id JOIN companies c ON c.id=l.company_id"):
        P = main.PROGRAMS.get(e["program"])
        if not P:
            continue
        passed, fin, cert = main.learner_status(con, e["id"], P.slug)
        if fin or cert or today.date() >= main.access_ends(e["enrolled_at"], P):
            continue
        nudges = con.execute("SELECT COUNT(*) FROM outbox WHERE kind LIKE 'nudge_%' AND ref LIKE ?",
                             (f"{e['id']}:{P.slug}%",)).fetchone()[0]
        if nudges >= MAX_NUDGES:
            continue
        link = f"{main.base_url()}/login/{e['token']}"
        base = dict(name=e["name"], email=e["email"], link=link, max_nudges=MAX_NUDGES)
        if not e["first_login_at"]:
            ref = f"{e['id']}:{P.slug}:start"
            if _days_ago(e["enrolled_at"], today) >= START_AFTER_DAYS and not sent("nudge_start", ref):
                out.append(dict(to=e["email"], kind="nudge_start", ref=ref, template="reminder_learner",
                                subject=f"Your {P.short} course is waiting", ctx=dict(base, eyebrow="Ready when you are",
                                headline=f"your place on {P.title} is ready.",
                                body=f"{e['company']} enrolled you {int(_days_ago(e['enrolled_at'], today))} days ago. "
                                     f"Module 1 takes about {P.modules[0]['minutes']} minutes, and you can stop and "
                                     "come back at any time.", cta="Start module 1")))
            continue
        ref = f"{e['id']}:{P.slug}:continue"
        last_sent = sent("nudge_continue", ref)
        if (_days_ago(last_activity(con, e["id"], P.slug), today) >= CONTINUE_AFTER_DAYS
                and _days_ago(last_sent, today) >= CONTINUE_EVERY_DAYS):
            left = P.n_modules - len(passed)
            out.append(dict(to=e["email"], kind="nudge_continue", ref=ref, template="reminder_learner",
                            subject=f"Pick up where you left off: {P.short}", ctx=dict(base, eyebrow="Keep going",
                            headline=f"you've passed {len(passed)} of {P.n_modules} modules.",
                            body=(f"{left} module{'s' if left != 1 else ''} to go, then the final assessment. "
                                  if left else "All modules are done: the final assessment is unlocked. ")
                                 + "Your personal study plan shows the topics worth a second look.",
                            cta="Continue the course")))
    month = today.strftime("%Y-%m")  # one digest per company and program per calendar month
    for co in con.execute("SELECT * FROM companies"):
        for cp in main.company_programs(con, co["id"]):
            P = cp["P"]
            ref = f"{co['id']}:{P.slug}:{month}"
            if sent("admin_digest", ref):
                continue
            ctx = main.completion_report_ctx(con, co, cp, P)
            if not ctx["rows"]:
                continue
            horizon = (today.date() + timedelta(days=REFRESH_WINDOW_DAYS)).isoformat()
            refresh = [r["name"] for r in ctx["rows"] if r["refresh_due"] and r["refresh_due"] <= horizon]
            out.append(dict(to=co["admin_email"], kind="admin_digest", ref=ref, template="admin_digest",
                            subject=f"{P.short}: your team's progress ({today:%B %Y})",
                            ctx=dict(company=co["name"], program=P, k=ctx["k"], refresh=refresh,
                                     link=f"{main.base_url()}/login/{co['admin_token']}", max_nudges=MAX_NUDGES)))
    return out


def run(send: bool, today: datetime | None = None) -> list[dict]:
    from app import main
    today = today or datetime.now(timezone.utc)
    due = plan(main, today)
    for r in due:
        if send:
            main._email(r["to"], r["kind"], r["subject"], r["template"], r["ref"], **r["ctx"])()
    return due


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--send", action="store_true", help="send (or, with no email provider, log) the reminders")
    a = ap.parse_args(argv)
    due = run(a.send)
    for r in due:
        print(f"{'SENT' if a.send else 'DUE '}  {r['kind']:<15} {r['to']:<35} {r['subject']}")
    print(f"{len(due)} reminder(s) {'processed' if a.send else 'due (dry run; add --send)'}.")


if __name__ == "__main__":
    cli()
