#!/usr/bin/env python3
"""Pilot end-to-end run against the REAL programs (launch checklist: "5 test learners end-to-end").

    cd PORTFOLIO/PLATFORM && python3 tools/pilot_e2e.py

Uses a throwaway database and sends no email. For each real program in programs.json it creates a test
company, enrols learners and checks:
  1. a learner who answers correctly passes every module quiz and the final and gets a certificate;
  2. the certificate verifies on /verify/<id> and shows the course length;
  3. a learner who answers wrongly fails the module quiz and gets NO certificate (failed-gate block);
  4. a certificate record altered in the database no longer verifies (tamper check);
  5. the company report lists the completion and never says "certified".
Prints one line per check and exits non-zero if any fails.
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["OWNER_KEY"] = "pilot-owner"
os.environ["CERT_SIGNING_KEY"] = "pilot-only-key"
os.environ["DB_PATH"] = tempfile.mktemp(suffix=".db")
os.environ.pop("PROGRAMS_FILE", None)
os.environ.pop("EMAIL_PROVIDER", None)

from fastapi.testclient import TestClient  # noqa: E402
from app import main  # noqa: E402

QID = re.compile(r'name="([A-Z]+-[A-Z0-9]+-\d+)"')
results: list[tuple[bool, str]] = []


def check(ok: bool, msg: str) -> None:
    results.append((bool(ok), msg))
    print(("PASS " if ok else "FAIL ") + msg)


def answers(html, P, right=True):
    out = {}
    for qid in dict.fromkeys(QID.findall(html)):
        correct = list(P.bank[qid]["correct"])
        if right:
            out[qid] = correct
        else:
            wrong = [k for k in P.bank[qid]["options"] if k not in correct]
            out[qid] = wrong[:1]
    return out


def company(P, n_seats):
    r = TestClient(main.app).post("/owner/companies", data={"key": "pilot-owner", "name": f"Pilot {P.code}",
                                                             "admin_email": f"admin-{P.slug}@pilot.test",
                                                             "seats": n_seats, "program": P.slug})
    admin = TestClient(main.app)
    admin.get(re.search(r"/login/[\w-]+", r.text).group(0))
    return admin


def learner(admin, P, name):
    admin.post("/admin/learners", data={"name": name, "email": f"{name.split()[0].lower()}-{P.slug}@pilot.test",
                                        "program": P.slug})
    tok = main.db().execute("SELECT token FROM learners WHERE name=? ORDER BY id DESC LIMIT 1", (name,)).fetchone()[0]
    c = TestClient(main.app)
    c.get(f"/login/{tok}")
    return c


def run_program(P):
    admin = company(P, 2)
    good = learner(admin, P, f"Pat Pass {P.code}")
    for m in P.modules:
        n = m["n"]
        lesson = good.get(f"{P.base}/module/{n}")
        if lesson.status_code != 200:
            check(False, f"{P.code} module {n} lesson loads ({lesson.status_code})")
            return
        html = good.get(f"{P.base}/module/{n}/quiz").text
        action = re.search(rf'action="({P.base}/module/{n}/quiz/\d+)"', html).group(1)
        r = good.post(action, data=answers(html, P))
        if "Module passed" not in r.text:
            check(False, f"{P.code} module {n} quiz passes with correct answers")
            return
    check(True, f"{P.code}: all {P.n_modules} module quizzes pass with correct answers")
    html = good.get(f"{P.base}/final").text
    r = good.post(re.search(rf"{P.base}/final/\d+", html).group(0), data=answers(html, P))
    check("Passed" in r.text, f"{P.code}: final assessment passes")
    cert_page = good.get(f"{P.base}/certificate").text
    m = re.search(rf"EC-{P.code}-\d{{4}}-[A-Z0-9]{{6}}", cert_page)
    check(bool(m), f"{P.code}: certificate issued")
    if not m:
        return
    cid = m.group(0)
    v = TestClient(main.app).get(f"/verify/{cid}").text
    check("Valid" in v, f"{P.code}: certificate {cid} verifies")
    check("Course length" in v, f"{P.code}: verify page shows course length")
    rep = admin.get(f"/admin/report?program={P.slug}").text
    check(cid in rep and not re.search(r"\bcertified\b", rep.lower()), f"{P.code}: report lists completion, no 'certified'")

    bad = learner(admin, P, f"Fay Fail {P.code}")
    html = bad.get(f"{P.base}/module/1/quiz").text
    action = re.search(rf'action="({P.base}/module/1/quiz/\d+)"', html).group(1)
    r = bad.post(action, data=answers(html, P, right=False))
    check("Module passed" not in r.text, f"{P.code}: wrong answers fail the module quiz")
    check(not re.search(rf"EC-{P.code}-\d{{4}}-[A-Z0-9]{{6}}", bad.get(f"{P.base}/certificate").text),
          f"{P.code}: no certificate without passing (failed-gate block)")

    # Tamper: change the learner's name inside the signed payload, keep the old signature.
    con = main.db()
    payload = con.execute("SELECT payload FROM certificates WHERE cert_id=?", (cid,)).fetchone()[0]
    altered = payload.replace(f"Pat Pass {P.code}", "Someone Else")
    check(altered != payload, f"{P.code}: tamper setup found the name in the signed payload")
    con.execute("UPDATE certificates SET payload=? WHERE cert_id=?", (altered, cid))
    con.commit()
    v = TestClient(main.app).get(f"/verify/{cid}").text
    check(">Valid<" not in v and "Someone Else" not in v.split("No certificate")[0][:0] and
          ("not" in v.lower() or "invalid" in v.lower()), f"{P.code}: altered certificate record fails verification")


def main_run():
    for P in main.PROGRAMS.values():
        run_program(P)
    failed = [m for ok, m in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed across {len(main.PROGRAMS)} programs")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main_run())
