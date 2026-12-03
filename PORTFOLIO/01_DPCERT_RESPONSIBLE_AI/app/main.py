"""Governed AI Academy: learning platform MVP.

Companies buy seats. A company admin adds employees. Each employee signs in with a
personal link, studies 8 modules, passes auto-graded quizzes and a final assessment
(graded on the server, so answers never reach the browser) and receives their own
certificate, which anyone can check at /verify/<id>.

Run locally:
    pip install -r app/requirements.txt
    OWNER_KEY=change-me CERT_SIGNING_KEY=change-me uvicorn app.main:app --reload
    (from PORTFOLIO/01_DPCERT_RESPONSIBLE_AI)

Env vars:
    OWNER_KEY          secret for the owner console (/owner)
    CERT_SIGNING_KEY   HMAC key for certificates (keep forever; rotating breaks old verification)
    DB_PATH            SQLite file (default app/academy.db)
    BASE_URL           public URL used in invite links (default http://localhost:8000)
"""
from __future__ import annotations

import csv
import html
import io
import json
import os
import random
import secrets
import sqlite3
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "site"))
import certificate_service as certs  # noqa: E402
from modules import MODULES  # noqa: E402

PASS = 0.75
FINAL_ITEMS = 20
COURSE_VERSION = "1.0-draft"
BANK = {q["id"]: q for q in json.loads((ROOT / "data/question_bank.json").read_text())["items"]}
MOD = {m["n"]: m for m in MODULES}

SCHEMA = """
CREATE TABLE IF NOT EXISTS companies(id INTEGER PRIMARY KEY, name TEXT NOT NULL, seats INTEGER NOT NULL,
  admin_email TEXT NOT NULL, admin_token TEXT UNIQUE NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS learners(id INTEGER PRIMARY KEY, company_id INTEGER REFERENCES companies(id),
  email TEXT NOT NULL, name TEXT NOT NULL, token TEXT UNIQUE NOT NULL, created_at TEXT NOT NULL,
  first_login_at TEXT, UNIQUE(company_id, email));
CREATE TABLE IF NOT EXISTS module_results(learner_id INTEGER, module INTEGER, score REAL, passed INTEGER, at TEXT);
CREATE TABLE IF NOT EXISTS final_attempts(id INTEGER PRIMARY KEY, learner_id INTEGER, items TEXT NOT NULL,
  score REAL, passed INTEGER, started_at TEXT, submitted_at TEXT);
CREATE TABLE IF NOT EXISTS certificates(cert_id TEXT PRIMARY KEY, learner_id INTEGER UNIQUE, payload TEXT NOT NULL,
  signature TEXT NOT NULL, issued_at TEXT NOT NULL, revoked_at TEXT);
CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY, at TEXT, actor TEXT, action TEXT, detail TEXT);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def db() -> sqlite3.Connection:
    con = sqlite3.connect(os.environ.get("DB_PATH", str(ROOT / "app/academy.db")))
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def audit(con, actor, action, detail=""):
    con.execute("INSERT INTO audit_log(at, actor, action, detail) VALUES (?,?,?,?)", (now(), actor, action, detail))


def base_url() -> str:
    return os.environ.get("BASE_URL", "http://localhost:8000").rstrip("/")


app = FastAPI(title="Governed AI Academy", docs_url=None, redoc_url=None)
e = html.escape

# ------------------------------------------------------------------ page shell
CSS = """
:root{--bg:#f5f7f8;--surface:#fff;--ink:#15212b;--muted:#56656f;--line:#d9e0e4;--accent:#0d6b61;--accent-soft:#e2f1ee;
--flag:#9a5b00;--flag-soft:#fbf0dc;--good:#1d7a3a;--bad:#b3261e}
@media (prefers-color-scheme:dark){:root{--bg:#0e1519;--surface:#151f25;--ink:#e4eaed;--muted:#9aa9b2;--line:#26343c;
--accent:#4cc0b0;--accent-soft:#16302d;--flag:#e3a84f;--flag-soft:#2e2414;--good:#5cc97f;--bad:#f08a80;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 Inter,system-ui,sans-serif}
.wrap{max-width:960px;margin:0 auto;padding:20px max(16px,env(safe-area-inset-right)) 48px max(16px,env(safe-area-inset-left))}
header{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:20px}
.brand{font:700 19px 'Space Grotesk',system-ui,sans-serif;color:var(--ink);text-decoration:none}
h1,h2,h3{font-family:'Space Grotesk',system-ui,sans-serif;letter-spacing:-.01em;text-wrap:balance}
h1{font-size:28px;margin:0 0 8px}p,li{max-width:70ch}
.eyebrow{font:500 12px 'JetBrains Mono',monospace;text-transform:uppercase;letter-spacing:.08em;color:var(--accent)}
.cite{font:500 11.5px 'JetBrains Mono',monospace;color:var(--accent);background:var(--accent-soft);padding:2px 6px;border-radius:4px;white-space:nowrap}
.verify{font:500 11.5px 'JetBrains Mono',monospace;color:var(--flag);background:var(--flag-soft);padding:2px 6px;border-radius:4px}
.box,.q{border:1px solid var(--line);background:var(--surface);border-radius:10px;padding:16px 18px;margin-top:14px}
.scenario{border-left:3px solid var(--accent)}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}
.btn,button{display:inline-block;font:600 14px Inter,system-ui,sans-serif;padding:11px 16px;border-radius:7px;background:var(--accent);color:var(--bg);border:0;cursor:pointer;text-decoration:none}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
input[type=text],input[type=email],input[type=number],input[type=password]{font:15px Inter,system-ui,sans-serif;padding:10px 12px;border:1px solid var(--line);border-radius:7px;background:var(--surface);color:var(--ink);width:100%;max-width:420px}
label.opt{display:grid;grid-template-columns:20px 1fr;gap:8px;padding:8px 10px;border:1px solid var(--line);border-radius:7px;margin-top:6px;cursor:pointer}
.right{border-color:var(--good)!important}.wrong{border-color:var(--bad)!important}
.pill{font:600 12px Inter,sans-serif;padding:4px 9px;border-radius:20px}
.pass{color:var(--good);background:color-mix(in srgb,var(--good) 14%,transparent)}.fail{color:var(--bad);background:color-mix(in srgb,var(--bad) 14%,transparent)}
nav a,.brand:hover{color:var(--accent)}.muted{color:var(--muted)}.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:16px}
.cert{border:1px solid var(--line);background:var(--surface);border-radius:12px;padding:clamp(20px,5vw,44px);margin-top:18px}
.cert .name{font:700 clamp(26px,5vw,38px)/1.15 'Space Grotesk',sans-serif;margin:12px 0 4px}
code{font:13px 'JetBrains Mono',monospace;word-break:break-all}
"""
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600'
         '&family=Space+Grotesk:wght@600;700&family=JetBrains+Mono:wght@500&display=swap">')


def page(title: str, body: str, nav: str = "") -> HTMLResponse:
    return HTMLResponse(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · Governed AI Academy</title>
{FONTS}<style>{CSS}</style></head><body><div class="wrap">
<header><a class="brand" href="/">Governed AI Academy</a><nav class="muted">{nav}</nav></header>
{body}
<p class="muted" style="margin-top:40px;font-size:12px">Training content is general education, not legal advice.
Certificates confirm course completion; they are not accredited professional certifications.</p>
</div></body></html>""")


# ------------------------------------------------------------------ auth helpers
def current(request: Request):
    tok = request.cookies.get("gaa")
    if not tok:
        return None, None
    con = db()
    row = con.execute("SELECT * FROM learners WHERE token=?", (tok,)).fetchone()
    if row:
        return "learner", row
    row = con.execute("SELECT * FROM companies WHERE admin_token=?", (tok,)).fetchone()
    if row:
        return "admin", row
    return None, None


def need(request: Request, role: str):
    r, row = current(request)
    if r != role:
        raise HTTPException(status_code=401, detail="Please use your personal sign-in link.")
    return row


def owner_ok(key: str) -> bool:
    expected = os.environ.get("OWNER_KEY")
    return bool(expected) and secrets.compare_digest(key, expected)


# ------------------------------------------------------------------ public
@app.get("/", response_class=HTMLResponse)
def home():
    mods = "".join(f"<li>{e(m['title'])}</li>" for m in MODULES)
    return page("AI Governance Practitioner", f"""
<div class="eyebrow">Online · self-paced · auto-graded</div>
<h1>AI Governance Practitioner</h1>
<p>Train your team to run AI governance across the EU AI Act, GDPR, the NIST AI RMF, ISO/IEC 42001 and US state law.
Every rule is tied to its article or clause. Each learner who passes receives their own certificate, verifiable online.</p>
<ol>{mods}</ol>
<div class="box"><b>For companies:</b> buy seats, add your people, and download a completion report for your auditors.
Contact <code>equalityconsultation@gmail.com</code>.</div>
<div class="row"><a class="btn ghost" href="/verify">Verify a certificate</a></div>""")


@app.get("/login/{token}")
def login(token: str):
    con = db()
    lr = con.execute("SELECT * FROM learners WHERE token=?", (token,)).fetchone()
    ad = con.execute("SELECT * FROM companies WHERE admin_token=?", (token,)).fetchone()
    if not (lr or ad):
        raise HTTPException(404, "This sign-in link is not valid. Ask your company admin for a new one.")
    if lr and not lr["first_login_at"]:
        con.execute("UPDATE learners SET first_login_at=? WHERE id=?", (now(), lr["id"]))
        con.commit()
    resp = RedirectResponse("/learn" if lr else "/admin", status_code=303)
    resp.set_cookie("gaa", token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 180,
                    secure=base_url().startswith("https"))
    return resp


@app.get("/logout")
def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("gaa")
    return resp


# ------------------------------------------------------------------ owner console
@app.get("/owner", response_class=HTMLResponse)
def owner_form():
    return page("Owner console", """<h1>Owner console</h1><p>Create a customer company and its seats.</p>
<form method="post" action="/owner/companies" class="box">
<p><label>Owner key<br><input type="password" name="key" required></label></p>
<p><label>Company name<br><input type="text" name="name" required></label></p>
<p><label>Admin email<br><input type="email" name="admin_email" required></label></p>
<p><label>Seats purchased<br><input type="number" name="seats" min="1" value="10" required></label></p>
<button>Create company</button></form>""")


@app.post("/owner/companies", response_class=HTMLResponse)
def owner_create(key: str = Form(...), name: str = Form(...), admin_email: str = Form(...), seats: int = Form(...)):
    if not owner_ok(key):
        raise HTTPException(403, "Wrong owner key.")
    if seats < 1:
        raise HTTPException(400, "Seats must be at least 1.")
    con = db()
    tok = secrets.token_urlsafe(32)
    con.execute("INSERT INTO companies(name, seats, admin_email, admin_token, created_at) VALUES (?,?,?,?,?)",
                (name.strip(), seats, admin_email.strip().lower(), tok, now()))
    audit(con, "owner", "create_company", f"{name} seats={seats}")
    con.commit()
    link = f"{base_url()}/login/{tok}"
    return page("Company created", f"""<h1>{e(name)} created</h1><p>{seats} seats. Send this admin sign-in link to
<b>{e(admin_email)}</b>. Anyone with the link can manage this company, so send it only to them.</p>
<div class="box"><code>{e(link)}</code></div><div class="row"><a class="btn ghost" href="/owner">Create another</a></div>""")


# ------------------------------------------------------------------ company admin
def learner_status(con, lid):
    passed = {r["module"] for r in con.execute("SELECT module FROM module_results WHERE learner_id=? AND passed=1", (lid,))}
    fin = con.execute("SELECT score FROM final_attempts WHERE learner_id=? AND passed=1 ORDER BY submitted_at LIMIT 1",
                      (lid,)).fetchone()
    cert = con.execute("SELECT cert_id, issued_at FROM certificates WHERE learner_id=? AND revoked_at IS NULL",
                       (lid,)).fetchone()
    return passed, fin, cert


@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request):
    co = need(request, "admin")
    con = db()
    rows = con.execute("SELECT * FROM learners WHERE company_id=? ORDER BY name", (co["id"],)).fetchall()
    trs = []
    for r in rows:
        passed, fin, cert = learner_status(con, r["id"])
        status = (f'<span class="pill pass">Certified {e(cert["issued_at"][:10])}</span>' if cert else
                  f"{len(passed)}/8 modules" + (" · final passed" if fin else ""))
        link = f"{base_url()}/login/{r['token']}"
        trs.append(f"<tr><td>{e(r['name'])}<br><span class='muted'>{e(r['email'])}</span></td><td>{status}</td>"
                   f"<td>{'signed in' if r['first_login_at'] else 'not yet'}</td>"
                   f"<td><details><summary>Show link</summary><code>{e(link)}</code></details></td></tr>")
    used = len(rows)
    return page("Company admin", f"""
<div class="eyebrow">Company admin</div><h1>{e(co['name'])}</h1>
<p>{used} of {co['seats']} seats used.</p>
<form method="post" action="/admin/learners" class="box">
<h3 style="margin-top:0">Add a learner</h3>
<p><label>Full name<br><input type="text" name="name" required></label></p>
<p><label>Work email<br><input type="email" name="email" required></label></p>
<button {'disabled' if used >= co['seats'] else ''}>Add learner</button>
{'<p class="muted">All seats are used. Contact us to add more.</p>' if used >= co['seats'] else ''}
</form>
<h2>Learners</h2><div class="tablewrap"><table><tr><th>Learner</th><th>Progress</th><th>Signed in</th><th>Personal link</th></tr>
{''.join(trs) or '<tr><td colspan=4 class="muted">No learners yet. Add your first one above.</td></tr>'}</table></div>
<div class="row"><a class="btn ghost" href="/admin/report.csv">Download completion report (CSV)</a></div>
<p class="muted">Send each person their own link. Each link signs in one learner only.</p>""",
                nav='<a href="/logout">Sign out</a>')


@app.post("/admin/learners")
def admin_add(request: Request, name: str = Form(...), email: str = Form(...)):
    co = need(request, "admin")
    con = db()
    used = con.execute("SELECT COUNT(*) FROM learners WHERE company_id=?", (co["id"],)).fetchone()[0]
    if used >= co["seats"]:
        raise HTTPException(400, "All seats are used.")
    try:
        con.execute("INSERT INTO learners(company_id, email, name, token, created_at) VALUES (?,?,?,?,?)",
                    (co["id"], email.strip().lower(), name.strip(), secrets.token_urlsafe(32), now()))
    except sqlite3.IntegrityError:
        raise HTTPException(400, "That email is already a learner in your company.")
    audit(con, f"admin:{co['id']}", "add_learner", email)
    con.commit()
    return RedirectResponse("/admin", status_code=303)


@app.get("/admin/report.csv")
def admin_report(request: Request):
    co = need(request, "admin")
    con = db()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["name", "email", "modules_passed", "final_passed", "final_score", "certificate_id", "certificate_issued",
                "course_version", "refresh_due"])
    for r in con.execute("SELECT * FROM learners WHERE company_id=? ORDER BY name", (co["id"],)):
        passed, fin, cert = learner_status(con, r["id"])
        issued = cert["issued_at"][:10] if cert else ""
        refresh = f"{int(issued[:4]) + 1}{issued[4:]}" if issued else ""
        w.writerow([r["name"], r["email"], len(passed), bool(fin), round(fin["score"] * 100) if fin else "",
                    cert["cert_id"] if cert else "", issued, COURSE_VERSION, refresh])
    return Response(out.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="completion-report-{date.today()}.csv"'})


# ------------------------------------------------------------------ learner
def q_html(q, i, graded=None):
    multi = len(q["correct"]) > 1
    opts = []
    for k, v in q["options"].items():
        cls = ""
        if graded is not None:
            if k in q["correct"]:
                cls = "right"
            elif k in graded:
                cls = "wrong"
        chk = "checked" if graded and k in graded else ""
        opts.append(f'<label class="opt {cls}"><input type="{"checkbox" if multi else "radio"}" name="{q["id"]}" '
                    f'value="{k}" {chk} {"disabled" if graded is not None else ""}><span>{e(v)}</span></label>')
    fb = ""
    if graded is not None:
        ok = sorted(graded) == sorted(q["correct"])
        why = "".join(f"<br><b>Why not {k}:</b> {e(q['distractor_explanations'].get(k, ''))}"
                      for k in graded if k not in q["correct"])
        fb = f'<p class="muted"><b>{"Correct." if ok else "Not quite."}</b> {e(q["explanation"])}{why}</p>'
    return (f'<div class="q"><div class="muted" style="font-size:12px">Question {i + 1}'
            f'{" · select all that apply" if multi else ""} · {e(q["source"]["pinpoint"])}</div>'
            f'<b>{e(q["stem"])}</b>{"".join(opts)}{fb}</div>')


async def answers(request: Request, ids):
    form = await request.form()
    return {i: sorted(form.getlist(i)) for i in ids}


def score(ans):
    right = sum(1 for i, a in ans.items() if a == sorted(BANK[i]["correct"]))
    return right / len(ans) if ans else 0.0


@app.get("/learn", response_class=HTMLResponse)
def learn(request: Request):
    lr = need(request, "learner")
    con = db()
    passed, fin, cert = learner_status(con, lr["id"])
    done = '<span class="pill pass">Passed</span>'
    items = "".join(
        f'<tr><td>M{m["n"]}</td><td><a href="/learn/module/{m["n"]}">{e(m["title"])}</a></td>'
        f'<td>{done if m["n"] in passed else "Not yet"}</td></tr>' for m in MODULES)
    nxt = ("/learn/certificate" if fin else "/learn/final" if len(passed) == 8 else
           f"/learn/module/{min(set(MOD) - passed)}")
    label = "View certificate" if fin else "Take final assessment" if len(passed) == 8 else "Continue"
    return page("My course", f"""<div class="eyebrow">Welcome</div><h1>{e(lr['name'])}</h1>
<p>{len(passed)} of 8 modules passed.{' Final passed.' if fin else ''}</p>
<div class="tablewrap"><table><tr><th></th><th>Module</th><th>Status</th></tr>{items}</table></div>
<div class="row"><a class="btn" href="{nxt}">{label}</a></div>""", nav='<a href="/logout">Sign out</a>')


@app.get("/learn/module/{n}", response_class=HTMLResponse)
def module(n: int, request: Request):
    need(request, "learner")
    m = MOD.get(n)
    if not m:
        raise HTTPException(404, "No such module.")
    qs = [q for q in BANK.values() if q["objective"].startswith(f"LO{n}.")]
    random.shuffle(qs)
    body = "".join(q_html(q, i) for i, q in enumerate(qs))
    return page(m["title"], f"""<div class="eyebrow">Module {n} of 8 · {m['minutes']} min</div><h1>{e(m['title'])}</h1>
{m['html']}<h2>Module {n} quiz</h2><p class="muted">Pass mark 75%. You can retake it as often as you need.</p>
<form method="post">{body}<input type="hidden" name="_ids" value="{','.join(q['id'] for q in qs)}">
<div class="row"><button>Submit answers</button><a class="btn ghost" href="/learn">Back to my course</a></div></form>""",
                nav='<a href="/learn">My course</a>')


@app.post("/learn/module/{n}", response_class=HTMLResponse)
async def module_submit(n: int, request: Request):
    lr = need(request, "learner")
    if n not in MOD:
        raise HTTPException(404)
    valid = [q["id"] for q in BANK.values() if q["objective"].startswith(f"LO{n}.")]
    ans = await answers(request, valid)
    pct = score(ans)
    ok = pct >= PASS
    con = db()
    con.execute("INSERT INTO module_results VALUES (?,?,?,?,?)", (lr["id"], n, pct, int(ok), now()))
    con.commit()
    review = "".join(q_html(BANK[i], k, a) for k, (i, a) in enumerate(ans.items()))
    nxt = (f'<a class="btn" href="/learn/module/{n + 1}">Next: module {n + 1}</a>' if ok and n < 8 else
           '<a class="btn" href="/learn/final">Go to final assessment</a>' if ok else
           f'<a class="btn" href="/learn/module/{n}">Retake</a>')
    return page("Result", f"""<h1>{round(pct * 100)}% <span class="pill {'pass' if ok else 'fail'}">
{'Module passed' if ok else 'Not passed yet'}</span></h1><div class="row">{nxt}</div>{review}""",
                nav='<a href="/learn">My course</a>')


@app.get("/learn/final", response_class=HTMLResponse)
def final(request: Request):
    lr = need(request, "learner")
    con = db()
    passed, fin, _ = learner_status(con, lr["id"])
    if len(passed) < 8:
        return page("Final", f"<h1>Pass all 8 modules first</h1><p>You have passed {len(passed)} of 8.</p>"
                             '<a class="btn" href="/learn">Back to my course</a>')
    items = random.sample(list(BANK), min(FINAL_ITEMS, len(BANK)))
    cur = con.execute("INSERT INTO final_attempts(learner_id, items, started_at) VALUES (?,?,?)",
                      (lr["id"], json.dumps(items), now()))
    con.commit()
    body = "".join(q_html(BANK[i], k) for k, i in enumerate(items))
    return page("Final assessment", f"""<div class="eyebrow">{len(items)} questions · pass mark 75%</div>
<h1>Final assessment</h1><form method="post" action="/learn/final/{cur.lastrowid}">{body}
<div class="row"><button>Submit final assessment</button></div></form>""")


@app.post("/learn/final/{attempt_id}", response_class=HTMLResponse)
async def final_submit(attempt_id: int, request: Request):
    lr = need(request, "learner")
    con = db()
    att = con.execute("SELECT * FROM final_attempts WHERE id=? AND learner_id=? AND submitted_at IS NULL",
                      (attempt_id, lr["id"])).fetchone()
    if not att:
        raise HTTPException(400, "This attempt was already submitted. Start a new one.")
    ans = await answers(request, json.loads(att["items"]))
    pct = score(ans)
    ok = pct >= PASS
    con.execute("UPDATE final_attempts SET score=?, passed=?, submitted_at=? WHERE id=?", (pct, int(ok), now(), attempt_id))
    con.commit()
    review = "".join(q_html(BANK[i], k, a) for k, (i, a) in enumerate(ans.items()))
    nxt = ('<a class="btn" href="/learn/certificate">Get your certificate</a>' if ok else
           '<a class="btn" href="/learn/final">Try a new set of questions</a>')
    return page("Final result", f"""<h1>{round(pct * 100)}% <span class="pill {'pass' if ok else 'fail'}">
{'Passed' if ok else 'Not passed yet'}</span></h1><div class="row">{nxt}</div>{review}""")


def cert_card(c: dict, status: str = "") -> str:
    return f"""<div class="cert"><div class="eyebrow">Certificate of Completion {status}</div>
<div class="name">{e(c['learner_name'])}</div><div>has completed the course and passed its assessments in</div>
<h2 style="margin:6px 0">{e(c['course_title'])}</h2>
<div class="tablewrap"><table><tr><th>Certificate ID</th><th>Issued</th><th>Course version</th><th>Issued by</th></tr>
<tr><td><code>{e(c['cert_id'])}</code></td><td>{e(c['issued_on'])}</td><td>{e(c['course_version'])}</td>
<td>Governed AI Academy</td></tr></table></div>
<p class="muted" style="font-size:12px">{e(c['statement'])}</p>
<p class="muted" style="font-size:12px">Check it at {e(base_url())}/verify/{e(c['cert_id'])}</p></div>"""


@app.get("/learn/certificate", response_class=HTMLResponse)
def my_certificate(request: Request):
    lr = need(request, "learner")
    con = db()
    row = con.execute("SELECT payload FROM certificates WHERE learner_id=?", (lr["id"],)).fetchone()
    if not row:
        passed, fin, _ = learner_status(con, lr["id"])
        try:
            c = certs.issue(lr["name"], "P1", COURSE_VERSION, date.today().isoformat(),
                            final_score=fin["score"] if fin else 0.0, modules_passed=len(passed),
                            identity_confirmed=bool(lr["first_login_at"]), seat_active=lr["company_id"] is not None)
        except certs.IneligibleError as ex:
            return page("Certificate", f"<h1>Not yet</h1><p>To get your certificate: {e(str(ex))}.</p>"
                                       '<a class="btn" href="/learn">Back to my course</a>')
        payload = {k: getattr(c, k) for k in ("cert_id", "learner_name", "product", "course_title", "course_version",
                                              "issued_on", "statement")}
        con.execute("INSERT INTO certificates VALUES (?,?,?,?,?,NULL)",
                    (c.cert_id, lr["id"], json.dumps(payload), c.signature, now()))
        audit(con, f"learner:{lr['id']}", "certificate_issued", c.cert_id)
        con.commit()
        row = {"payload": json.dumps(payload)}
    return page("Your certificate", "<h1>Congratulations</h1>" + cert_card(json.loads(row["payload"])),
                nav='<a href="/learn">My course</a>')


@app.get("/verify", response_class=HTMLResponse)
def verify_form(id: str = ""):
    if id:
        return RedirectResponse(f"/verify/{id.strip()}", status_code=303)
    return page("Verify a certificate", """<h1>Verify a certificate</h1><form class="box" method="get" action="/verify">
<p><label>Certificate ID<br><input type="text" name="id" placeholder="GAA-P1-2027-XXXXXX" required></label></p>
<button>Check</button></form>""")


@app.get("/verify/{cert_id}", response_class=HTMLResponse)
def verify(cert_id: str):
    con = db()
    row = con.execute("SELECT * FROM certificates WHERE cert_id=?", (cert_id,)).fetchone()
    if not row:
        return page("Not found", f"<h1>No certificate found</h1><p>There is no certificate with ID <code>{e(cert_id)}</code>. "
                                 "Check the ID and try again.</p>")
    p = json.loads(row["payload"])
    c = certs.Certificate(**p, signature=row["signature"])
    ok, why = certs.verify(c, revoked={cert_id} if row["revoked_at"] else set())
    pill = '<span class="pill pass">Valid</span>' if ok else f'<span class="pill fail">Not valid: {e(why)}</span>'
    return page("Certificate check", f"<h1>Certificate check {pill}</h1>" + cert_card(p))
