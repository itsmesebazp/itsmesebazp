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
    CONTACT_EMAIL      sales contact shown on the site
"""
from __future__ import annotations

import csv
import hashlib
import html
import hmac
import io
import json
import os
import math
import random
import re
import secrets
import sqlite3
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

from fastapi import BackgroundTasks, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

import qrcode
import qrcode.image.svg

from . import mailer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "site"))
import certificate_service as certs  # noqa: E402
from modules import MODULES  # noqa: E402

PASS = 0.75
FINAL_ITEMS = 20
MODULE_QUIZ_ITEMS = 10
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
CREATE TABLE IF NOT EXISTS module_attempts(id INTEGER PRIMARY KEY, learner_id INTEGER, module INTEGER, items TEXT NOT NULL,
  started_at TEXT, submitted_at TEXT);
CREATE TABLE IF NOT EXISTS login_links(token TEXT PRIMARY KEY, kind TEXT NOT NULL, subject_id INTEGER NOT NULL,
  email TEXT NOT NULL, created_at TEXT NOT NULL, expires_at TEXT NOT NULL, used_at TEXT);
"""
SCHEMA += mailer.OUTBOX_SCHEMA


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


APP_DIR = Path(__file__).resolve().parent
CONTACT = os.environ.get("CONTACT_EMAIL", "equalityconsultation@gmail.com")
POSTAL_ADDRESS = os.environ.get("POSTAL_ADDRESS", "")
SIGNIN_MINUTES = 30
COURSE_TITLE = "AI Governance Practitioner"

app = FastAPI(title="Governed AI Academy", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
app.mount("/templates", StaticFiles(directory=APP_DIR / "static" / "templates"), name="worksheets")
templates = Jinja2Templates(directory=APP_DIR / "templates")

# ------------------------------------------------------------------ template globals
ICONS = {
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-left": '<path d="M19 12H5M11 18l-6-6 6-6"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5M9 7h6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "shield": '<path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="m8.5 13.5-1.5 7.5 5-3 5 3-1.5-7.5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14.5a6.5 6.5 0 0 1 3.5 5.5"/>',
    "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "quiz": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "printer": '<path d="M7 9V3h10v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8v.01"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "logout": '<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 17l5-5-5-5M15 12H4"/>',
    "home": '<path d="M4 11 12 4l8 7v9H4z"/><path d="M10 20v-6h4v6"/>',
    "moon": '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
    "scale": '<path d="M12 4v16M7 20h10M5 8h14M5 8l-3 6a3 3 0 0 0 6 0zM19 8l-3 6a3 3 0 0 0 6 0z"/>',
    "building": '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M9 7h1M14 7h1M9 11h1M14 11h1M9 15h1M14 15h1"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
}


def _seal_points(n=36, r1=58, r2=53.5):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n
        pts.append(f"{60 + r * math.cos(a):.2f},{60 + r * math.sin(a):.2f}")
    return " ".join(pts)


def _asset_version():
    h = hashlib.sha256()
    for f in sorted(p for p in (APP_DIR / "static").glob("*") if p.is_file()):
        h.update(f.read_bytes())
    return h.hexdigest()[:10]


def _initials(name: str) -> str:
    parts = [p for p in re.split(r"\s+", (name or "").strip()) if p]
    return ((parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")) if parts else "?").upper()


def _longdate(iso: str) -> str:
    try:
        d = date.fromisoformat(iso[:10])
        return f"{d.day} {d.strftime('%B %Y')}"
    except (ValueError, TypeError):
        return iso


templates.env.globals.update(ICONS=ICONS, SEAL_POINTS=_seal_points(), ASSET_V=_asset_version(), CONTACT=CONTACT,
                             POSTAL_ADDRESS=POSTAL_ADDRESS,
                             COURSE_VERSION=COURSE_VERSION)
templates.env.filters.update(initials=_initials, longdate=_longdate)


def render(request: Request, name: str, status_code: int = 200, **ctx):
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)


# ------------------------------------------------------------------ email
def _email(to, kind, subject, template, ref="", **ctx):
    ctx.update(subject=subject, base=base_url(), module_count=len(MODULES))
    html_ = templates.get_template(f"email/{template}.html").render(**ctx)
    text = re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", re.sub(r'<a href="([^"]+)"[^>]*>[^<]*</a>', r"\1", html_)))
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith(("{", "<!")))
    text = html.unescape(text)
    return lambda: mailer.send(db, to, kind, subject, html_, text, ref)


def invite_learner(bg: BackgroundTasks, learner, company_name):
    bg.add_task(_email(learner["email"], "invite", f"{company_name} enrolled you in AI Governance Practitioner",
                       "invite_learner", ref=f"learner:{learner['id']}", name=learner["name"].split()[0],
                       company=company_name, email=learner["email"], link=f"{base_url()}/login/{learner['token']}",
                       preheader="Your personal link to start the course."))


def invite_admin(bg: BackgroundTasks, company):
    bg.add_task(_email(company["admin_email"], "admin_invite", f"Your team dashboard for {company['name']}",
                       "invite_admin", ref=f"company:{company['id']}", company=company["name"], seats=company["seats"],
                       email=company["admin_email"], link=f"{base_url()}/login/{company['admin_token']}",
                       preheader="Add your team and track their progress."))


# ------------------------------------------------------------------ course content prep
def prep_lesson(raw: str):
    toc = []

    def h2(m):
        n = len(toc) + 1
        toc.append((f"s{n}", re.sub(r"<[^>]+>", "", m.group(1))))
        return f'<h2 id="s{n}" data-n="{n}">{m.group(1)}</h2>'

    out = re.sub(r"<h2>(.*?)</h2>", h2, raw)
    cites = list(dict.fromkeys(re.findall(r'<span class="cite">(.*?)</span>', raw)))
    return out, toc, cites


def module_items(n: int):
    return [q for q in BANK.values() if q["objective"].startswith(f"LO{n}.")]


def _spread(pool, k):
    """Pick k items, cycling through learning objectives so every objective is represented before any repeats."""
    by_lo = {}
    for q in random.sample(pool, len(pool)):
        by_lo.setdefault(q["objective"], []).append(q)
    groups, picked = list(by_lo.values()), []
    random.shuffle(groups)
    while len(picked) < min(k, len(pool)):
        for g in groups:
            if g and len(picked) < k:
                picked.append(g.pop())
    return picked


def draw_module_quiz(n: int):
    qs = _spread(module_items(n), MODULE_QUIZ_ITEMS)
    random.shuffle(qs)
    return qs


def draw_final():
    """FINAL_ITEMS questions spread evenly across the 8 modules (and their objectives), in random order."""
    per, extra = divmod(FINAL_ITEMS, len(MODULES))
    mods = random.sample([m["n"] for m in MODULES], len(MODULES))
    chosen = []
    for i, n in enumerate(mods):
        chosen += _spread(module_items(n), per + (1 if i < extra else 0))
    short = FINAL_ITEMS - len(chosen)
    if short > 0:
        rest = [q for q in BANK.values() if q not in chosen]
        chosen += random.sample(rest, min(short, len(rest)))
    random.shuffle(chosen)
    return [q["id"] for q in chosen]


LESSONS = {m["n"]: prep_lesson(m["html"]) for m in MODULES}
MODULE_META = [dict(n=m["n"], title=m["title"], minutes=m["minutes"], qcount=min(MODULE_QUIZ_ITEMS, len(module_items(m["n"]))),
                    cites=LESSONS[m["n"]][2]) for m in MODULES]
# Honest study-time claim: reading + exercises (computed per module) + 1.5 min per quiz and final question.
TOTAL_MINUTES = sum(m["minutes"] for m in MODULES) + 1.5 * (MODULE_QUIZ_ITEMS * len(MODULES) + FINAL_ITEMS)
TOTAL_HOURS = f"{round(TOTAL_MINUTES / 30) / 2:g}"


def qr_svg(url: str) -> str:
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, border=1)
    svg = img.to_string(encoding="unicode")
    return re.sub(r"^<\?xml[^>]*>\s*", "", svg)


def hours_label(minutes: int) -> str:
    if minutes <= 0:
        return "0 min"
    h, m = divmod(minutes, 60)
    return f"{h} h {m} min" if h and m else f"{h} h" if h else f"{m} min"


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
    return bool(expected) and bool(key) and secrets.compare_digest(key, expected)


def owner_cookie_value() -> str:
    return hmac.new(os.environ.get("OWNER_KEY", "").encode(), b"gaa-owner-session", hashlib.sha256).hexdigest()


def owner_session(request: Request) -> bool:
    v = request.cookies.get("gaa_owner", "")
    return bool(os.environ.get("OWNER_KEY")) and bool(v) and secrets.compare_digest(v, owner_cookie_value())


def secure_cookies() -> bool:
    return base_url().startswith("https")


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    copy = {
        401: ("Sign in with your personal link", "Your company admin sends each learner a personal sign-in link. "
              "Open that link on this device to continue.", "lock"),
        403: ("Access denied", str(exc.detail or "You don't have access to this page."), "lock"),
        404: ("Page not found", str(exc.detail) if exc.detail and exc.detail != "Not Found" else
              "We couldn't find that page.", "search"),
    }
    heading, body, badge = copy.get(exc.status_code, ("Something needs attention", str(exc.detail), "info"))
    if exc.status_code == 401:
        body = f"{exc.detail} {body}"
    back = request.headers.get("referer") if exc.status_code == 400 else None
    return render(request, "message.html", status_code=exc.status_code, heading=heading, body=body, badge=badge,
                  tone="bad", eyebrow=f"Error {exc.status_code}", cta_href=back or "/",
                  cta_label="Go back" if back else "Go to home page")


# ------------------------------------------------------------------ public
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    sample = dict(learner_name="Alex Morgan", course_title=COURSE_TITLE, cert_id="GAA-P1-2026-SAMPLE",
                  issued_on=date.today().isoformat(), course_version=COURSE_VERSION,
                  statement="Sample certificate. It confirms course completion and assessment performance. "
                            "It is not a professional certification and is not accredited.")
    return render(request, "landing.html", modules=MODULE_META, total_hours=TOTAL_HOURS, sample_cert=sample)


@app.get("/signin", response_class=HTMLResponse)
def signin(request: Request):
    return render(request, "signin.html", sent=False)


@app.post("/signin", response_class=HTMLResponse)
def signin_request(request: Request, bg: BackgroundTasks, email: str = Form(...)):
    email = email.strip().lower()
    con = db()
    recent = con.execute("SELECT COUNT(*) FROM outbox WHERE to_email=? AND kind='signin' AND at>?",
                         (email, datetime.fromtimestamp(datetime.now(timezone.utc).timestamp() - 15 * 60,
                                                        timezone.utc).isoformat(timespec="seconds"))).fetchone()[0]
    accounts = []
    if EMAIL_RE.match(email) and recent < 3:
        found = [("learner", r["id"], f"Course: {r['cname']}", "Sign in to your course") for r in con.execute(
            "SELECT l.id, c.name cname FROM learners l JOIN companies c ON c.id=l.company_id WHERE l.email=?", (email,))]
        found += [("admin", r["id"], f"Team dashboard: {r['name']}", "Open team dashboard") for r in con.execute(
            "SELECT id, name FROM companies WHERE admin_email=?", (email,))]
        expires = datetime.fromtimestamp(datetime.now(timezone.utc).timestamp() + SIGNIN_MINUTES * 60, timezone.utc)
        for kind, sid, label, cta in found:
            tok = secrets.token_urlsafe(32)
            con.execute("INSERT INTO login_links VALUES (?,?,?,?,?,?,NULL)",
                        (tok, kind, sid, email, now(), expires.isoformat(timespec="seconds")))
            accounts.append(dict(label=label, cta=cta, url=f"{base_url()}/signin/{tok}"))
        con.commit()
    if accounts:
        bg.add_task(_email(email, "signin", "Your Governed AI Academy sign-in link", "signin", minutes=SIGNIN_MINUTES,
                           accounts=accounts, preheader=f"Your link works once and expires in {SIGNIN_MINUTES} minutes."))
    # Same answer whether or not the address is registered, so the form can't be used to discover accounts.
    return render(request, "signin.html", sent=True, email=email)


@app.get("/signin/{token}")
def signin_link(request: Request, token: str):
    con = db()
    row = con.execute("SELECT * FROM login_links WHERE token=?", (token,)).fetchone()
    if not row or row["used_at"] or row["expires_at"] < now():
        return render(request, "message.html", status_code=400, heading="This sign-in link has expired",
                      badge="clock", tone="bad", eyebrow="Sign in",
                      body=f"Sign-in links work once and expire after {SIGNIN_MINUTES} minutes. Request a new one.",
                      cta_href="/signin", cta_label="Get a new link")
    if row["kind"] == "learner":
        target = con.execute("SELECT token FROM learners WHERE id=?", (row["subject_id"],)).fetchone()
    else:
        target = con.execute("SELECT admin_token AS token FROM companies WHERE id=?", (row["subject_id"],)).fetchone()
    if not target:
        raise HTTPException(404, "This account no longer exists.")
    con.execute("UPDATE login_links SET used_at=? WHERE token=?", (now(), token))
    con.commit()
    return login(target["token"])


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
    resp.set_cookie("gaa", token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 180, secure=secure_cookies())
    return resp


@app.get("/logout")
def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("gaa")
    return resp


# ------------------------------------------------------------------ owner console
def owner_page(request: Request, created=None):
    con = db()
    companies = []
    for c in con.execute("SELECT * FROM companies ORDER BY created_at DESC"):
        used = con.execute("SELECT COUNT(*) FROM learners WHERE company_id=?", (c["id"],)).fetchone()[0]
        certified = con.execute("SELECT COUNT(*) FROM certificates ce JOIN learners l ON l.id=ce.learner_id "
                                "WHERE l.company_id=? AND ce.revoked_at IS NULL", (c["id"],)).fetchone()[0]
        companies.append(dict(c, used=used, certified=certified, link=f"{base_url()}/login/{c['admin_token']}"))
    return render(request, "owner.html", authed=True, companies=companies, created=created,
                  email_on=mailer.enabled())


@app.get("/owner", response_class=HTMLResponse)
def owner_form(request: Request):
    if owner_session(request):
        return owner_page(request)
    return render(request, "owner.html", authed=False)


def _with_owner_cookie(resp):
    resp.set_cookie("gaa_owner", owner_cookie_value(), httponly=True, samesite="strict", max_age=60 * 60 * 12,
                    secure=secure_cookies())
    return resp


@app.post("/owner/login")
def owner_login(key: str = Form(...)):
    if not owner_ok(key):
        raise HTTPException(403, "Wrong owner key.")
    return _with_owner_cookie(RedirectResponse("/owner", status_code=303))


@app.get("/owner/logout")
def owner_logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("gaa_owner")
    return resp


@app.post("/owner/companies", response_class=HTMLResponse)
def owner_create(request: Request, bg: BackgroundTasks, name: str = Form(...), admin_email: str = Form(...), seats: int = Form(...),
                 key: str = Form("")):
    if not (owner_session(request) or owner_ok(key)):
        raise HTTPException(403, "Wrong owner key.")
    if seats < 1:
        raise HTTPException(400, "Seats must be at least 1.")
    con = db()
    tok = secrets.token_urlsafe(32)
    con.execute("INSERT INTO companies(name, seats, admin_email, admin_token, created_at) VALUES (?,?,?,?,?)",
                (name.strip(), seats, admin_email.strip().lower(), tok, now()))
    audit(con, "owner", "create_company", f"{name} seats={seats}")
    con.commit()
    company = con.execute("SELECT * FROM companies WHERE admin_token=?", (tok,)).fetchone()
    invite_admin(bg, company)
    created = dict(name=name.strip(), seats=seats, admin_email=admin_email.strip().lower(),
                   link=f"{base_url()}/login/{tok}", emailed=mailer.enabled())
    return _with_owner_cookie(owner_page(request, created))


# ------------------------------------------------------------------ status helpers
def learner_status(con, lid):
    passed = {r["module"] for r in con.execute("SELECT module FROM module_results WHERE learner_id=? AND passed=1", (lid,))}
    fin = con.execute("SELECT score FROM final_attempts WHERE learner_id=? AND passed=1 ORDER BY score DESC LIMIT 1",
                      (lid,)).fetchone()
    cert = con.execute("SELECT cert_id, issued_at FROM certificates WHERE learner_id=? AND revoked_at IS NULL",
                       (lid,)).fetchone()
    return passed, fin, cert


def learner_ctx(con, lr, current_key):
    """Sidebar and progress data shared by every learner page."""
    best = {r["module"]: r["best"] for r in con.execute(
        "SELECT module, MAX(score) best FROM module_results WHERE learner_id=? GROUP BY module", (lr["id"],))}
    passed, fin, cert = learner_status(con, lr["id"])
    nav = [dict(m, passed=m["n"] in passed, best=best.get(m["n"])) for m in MODULE_META]
    return dict(role="learner", current=current_key, nav_modules=nav, final_passed=bool(fin), home_href="/learn",
                user_name=lr["name"], user_sub="Learner", passed=passed, fin=fin, cert=cert, best=best)


# ------------------------------------------------------------------ company admin
@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request, added: int | None = None, skipped: int | None = None, resent: int | None = None):
    co = need(request, "admin")
    con = db()
    rows, finals = [], []
    for r in con.execute("SELECT * FROM learners WHERE company_id=? ORDER BY name", (co["id"],)).fetchall():
        passed, fin, cert = learner_status(con, r["id"])
        if fin:
            finals.append(fin["score"])
        inv = con.execute("SELECT at, status FROM outbox WHERE ref=? AND kind='invite' ORDER BY id DESC LIMIT 1",
                          (f"learner:{r['id']}",)).fetchone()
        rows.append(dict(id=r["id"], invite=dict(inv) if inv else None, name=r["name"], email=r["email"], passed=len(passed), signed_in=bool(r["first_login_at"]),
                         final=round(fin["score"] * 100) if fin else None, cert=bool(cert),
                         cert_date=date.fromisoformat(cert["issued_at"][:10]).strftime("%-d %b %Y") if cert else "",
                         link=f"{base_url()}/login/{r['token']}"))
    used = len(rows)
    certified = sum(r["cert"] for r in rows)
    k = dict(signed_in=sum(r["signed_in"] for r in rows), in_progress=sum(1 for r in rows if r["passed"] and not r["cert"]),
             certified=certified, cert_rate=round(certified / used * 100) if used else 0,
             avg_final=f"{round(sum(finals) / len(finals) * 100)}%" if finals else "–")
    flash = None
    if added is not None:
        flash = f"Added {added} learner{'s' if added != 1 else ''}."
        if added and mailer.enabled():
            flash += " Each one has been emailed their sign-in link."
        if skipped:
            flash += f" Skipped {skipped} line{'s' if skipped != 1 else ''} (duplicate, invalid, or no seats left)."
    if resent:
        flash = "Invite sent again." if mailer.enabled() else "Email sending is off, so nothing was sent. Copy the link instead."
    return render(request, "admin.html", role="admin", email_on=mailer.enabled(), co=co, rows=rows, used=used, k=k, flash=flash,
                  user_name=co["name"], user_sub="Company admin", home_href="/admin")


EMAIL_RE = re.compile(r"^[^@\s,<>]+@[^@\s,<>]+\.[^@\s,<>]+$")


def _add_learner(con, co, name, email):
    """Insert a learner. Returns the new row, or None if invalid or a duplicate."""
    email = email.strip().lower()
    name = name.strip()
    if not name or not EMAIL_RE.match(email):
        return None
    try:
        cur = con.execute("INSERT INTO learners(company_id, email, name, token, created_at) VALUES (?,?,?,?,?)",
                    (co["id"], email, name, secrets.token_urlsafe(32), now()))
    except sqlite3.IntegrityError:
        return None
    audit(con, f"admin:{co['id']}", "add_learner", email)
    return con.execute("SELECT * FROM learners WHERE id=?", (cur.lastrowid,)).fetchone()


@app.post("/admin/learners")
def admin_add(request: Request, bg: BackgroundTasks, name: str = Form(...), email: str = Form(...)):
    co = need(request, "admin")
    con = db()
    used = con.execute("SELECT COUNT(*) FROM learners WHERE company_id=?", (co["id"],)).fetchone()[0]
    if used >= co["seats"]:
        raise HTTPException(400, "All seats are used.")
    if not EMAIL_RE.match(email.strip()):
        raise HTTPException(400, "That email address doesn't look right.")
    row = _add_learner(con, co, name, email)
    if not row:
        raise HTTPException(400, "That email is already a learner in your company.")
    con.commit()
    invite_learner(bg, row, co["name"])
    return RedirectResponse("/admin?added=1", status_code=303)


@app.post("/admin/learners/bulk")
def admin_add_bulk(request: Request, bg: BackgroundTasks, lines: str = Form(...)):
    co = need(request, "admin")
    con = db()
    used = con.execute("SELECT COUNT(*) FROM learners WHERE company_id=?", (co["id"],)).fetchone()[0]
    added = skipped = 0
    new_rows = []
    for line in lines.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^(.*?)[\s,;\t]*<?([^\s,;<>]+@[^\s,;<>]+)>?$", line)
        row = None if not m or used >= co["seats"] else _add_learner(con, co, m.group(1).strip(" ,;\t\"'"), m.group(2))
        if not row:
            skipped += 1
            continue
        new_rows.append(row)
        added += 1
        used += 1
    con.commit()
    for row in new_rows:
        invite_learner(bg, row, co["name"])
    return RedirectResponse(f"/admin?{urlencode(dict(added=added, skipped=skipped))}", status_code=303)


@app.post("/admin/learners/{lid}/invite")
def admin_resend(request: Request, bg: BackgroundTasks, lid: int):
    co = need(request, "admin")
    row = db().execute("SELECT * FROM learners WHERE id=? AND company_id=?", (lid, co["id"])).fetchone()
    if not row:
        raise HTTPException(404, "No such learner.")
    invite_learner(bg, row, co["name"])
    return RedirectResponse("/admin?resent=1", status_code=303)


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
async def answers(request: Request, ids):
    form = await request.form()
    return {i: sorted(form.getlist(i)) for i in ids}


def grade(ans):
    items = [dict(q=BANK[i], given=a, ok=a == sorted(BANK[i]["correct"])) for i, a in ans.items()]
    right = sum(r["ok"] for r in items)
    return (right / len(items) if items else 0.0), right, items


@app.get("/learn", response_class=HTMLResponse)
def learn(request: Request):
    lr = need(request, "learner")
    con = db()
    ctx = learner_ctx(con, lr, "home")
    passed, fin = ctx["passed"], ctx["fin"]
    remaining = sum(m["minutes"] for m in MODULE_META if m["n"] not in passed)
    if fin:
        nxt = dict(eyebrow="Course complete", title="Your certificate is ready",
                   sub="View, print or share it, or add it to LinkedIn.", href="/learn/certificate", cta="View certificate")
    elif len(passed) == 8:
        nxt = dict(eyebrow="All modules passed", title="Take the final assessment",
                   sub=f"{FINAL_ITEMS} questions from across the course. Pass mark 75%.", href="/learn/final",
                   cta="Start final")
    else:
        m = MOD[min(set(MOD) - passed)]
        started = m["n"] in ctx["best"]
        nxt = dict(eyebrow=f"{'Continue' if passed or started else 'Start here'} · Module {m['n']}", title=m["title"],
                   sub=f"{m['minutes']} min read, then a short quiz.", href=f"/learn/module/{m['n']}",
                   cta="Continue" if passed or started else "Start module")
    bests = [ctx["best"][n] for n in passed]
    progress = (len(passed) + (1 if fin else 0)) / 9
    return render(request, "dashboard.html", learner=lr, next=nxt, passed_count=len(passed), progress=progress,
                  remaining_label=hours_label(remaining),
                  avg_label=f"{round(sum(bests) / len(bests) * 100)}%" if bests else "–",
                  final_pct=round(fin["score"] * 100) if fin else None, **ctx)


@app.get("/learn/module/{n}", response_class=HTMLResponse)
def module(n: int, request: Request):
    lr = need(request, "learner")
    if n not in MOD:
        raise HTTPException(404, "No such module.")
    ctx = learner_ctx(db(), lr, n)
    html_, toc, cites = LESSONS[n]
    m = ctx["nav_modules"][n - 1]
    return render(request, "lesson.html", m=m, lesson_html=html_, toc=toc, cites=cites, **ctx)


@app.get("/learn/module/{n}/quiz", response_class=HTMLResponse)
def module_quiz(n: int, request: Request):
    lr = need(request, "learner")
    if n not in MOD:
        raise HTTPException(404, "No such module.")
    qs = draw_module_quiz(n)
    con = db()
    cur = con.execute("INSERT INTO module_attempts(learner_id, module, items, started_at) VALUES (?,?,?,?)",
                      (lr["id"], n, json.dumps([q["id"] for q in qs]), now()))
    con.commit()
    ctx = learner_ctx(con, lr, n)
    return render(request, "quiz.html", items=qs, action=f"/learn/module/{n}/quiz/{cur.lastrowid}", intro=False,
                  eyebrow=f"Module {n} quiz · pass mark 75%", heading=MOD[n]["title"],
                  crumb=f"Module {n} quiz", submit_label="Submit answers", **ctx)


@app.post("/learn/module/{n}/quiz/{attempt_id}", response_class=HTMLResponse)
async def module_submit(n: int, attempt_id: int, request: Request):
    lr = need(request, "learner")
    if n not in MOD:
        raise HTTPException(404, "No such module.")
    con = db()
    att = con.execute("SELECT * FROM module_attempts WHERE id=? AND learner_id=? AND module=? AND submitted_at IS NULL",
                      (attempt_id, lr["id"], n)).fetchone()
    if not att:
        raise HTTPException(400, "This quiz was already submitted. Start a new attempt.")
    ans = await answers(request, json.loads(att["items"]))
    pct, right, items = grade(ans)
    ok = pct >= PASS
    con.execute("UPDATE module_attempts SET submitted_at=? WHERE id=?", (now(), attempt_id))
    con.execute("INSERT INTO module_results VALUES (?,?,?,?,?)", (lr["id"], n, pct, int(ok), now()))
    con.commit()
    ctx = learner_ctx(con, lr, n)
    all_done = len(ctx["passed"]) == 8
    if ok:
        nxt = ("/learn/final", "Go to the final assessment") if all_done else (
            (f"/learn/module/{min(set(MOD) - ctx['passed'])}", "Next module"))
        headline, sub = f"Module {n} passed.", ("All eight modules done. The final assessment is unlocked."
                                                 if all_done else "Nice work. Review anything you missed, then keep going.")
    else:
        nxt = (f"/learn/module/{n}/quiz", "Retake the quiz")
        headline, sub = "Not quite there yet.", f"You need 75% to pass. Review the lesson and the explanations below, then try again."
    return render(request, "result.html", pct=pct, right=right, total=len(items), ok=ok, pass_label="Module passed",
                  headline=headline, sub=sub, next_href=nxt[0], next_label=nxt[1],
                  back_href=f"/learn/module/{n}", back_label="Back to the lesson", review_items=items,
                  crumb=f"Module {n} result", **ctx)


@app.get("/learn/final", response_class=HTMLResponse)
def final(request: Request):
    lr = need(request, "learner")
    con = db()
    ctx = learner_ctx(con, lr, "final")
    if len(ctx["passed"]) < 8:
        left = 8 - len(ctx["passed"])
        return render(request, "message.html", layout="app_base.html", heading="Pass all 8 modules first",
                      badge="lock", eyebrow="Final assessment",
                      body=f"You have passed {len(ctx['passed'])} of 8 modules. {left} to go, then the final unlocks.",
                      cta_href="/learn", cta_label="Back to my course", **ctx)
    items = draw_final()
    cur = con.execute("INSERT INTO final_attempts(learner_id, items, started_at) VALUES (?,?,?)",
                      (lr["id"], json.dumps(items), now()))
    con.commit()
    return render(request, "quiz.html", items=[BANK[i] for i in items], action=f"/learn/final/{cur.lastrowid}",
                  intro=True, eyebrow=f"Final assessment · {len(items)} questions", heading=COURSE_TITLE,
                  crumb="Final assessment", submit_label="Submit final assessment", **ctx)


@app.post("/learn/final/{attempt_id}", response_class=HTMLResponse)
async def final_submit(attempt_id: int, request: Request):
    lr = need(request, "learner")
    con = db()
    att = con.execute("SELECT * FROM final_attempts WHERE id=? AND learner_id=? AND submitted_at IS NULL",
                      (attempt_id, lr["id"])).fetchone()
    if not att:
        raise HTTPException(400, "This attempt was already submitted. Start a new one.")
    ans = await answers(request, json.loads(att["items"]))
    pct, right, items = grade(ans)
    ok = pct >= PASS
    con.execute("UPDATE final_attempts SET score=?, passed=?, submitted_at=? WHERE id=?", (pct, int(ok), now(), attempt_id))
    con.commit()
    ctx = learner_ctx(con, lr, "final")
    if ok:
        nxt, headline, sub = ("/learn/certificate", "Get your certificate"), "You passed the final assessment.", \
            "Your certificate is ready. It has its own ID and can be checked by anyone."
    else:
        nxt, headline, sub = ("/learn/final", "Try a new set of questions"), "Not passed this time.", \
            "You need 75%. Review the explanations below. A new attempt draws different questions."
    return render(request, "result.html", pct=pct, right=right, total=len(items), ok=ok, pass_label="Passed",
                  headline=headline, sub=sub, next_href=nxt[0], next_label=nxt[1], back_href="/learn",
                  back_label="Back to my course", review_items=items, crumb="Final result", **ctx)


def linkedin_url(p: dict) -> str:
    d = date.fromisoformat(p["issued_on"])
    return "https://www.linkedin.com/profile/add?" + urlencode(dict(
        startTask="CERTIFICATION_NAME", name=f"Certificate of Completion: {p['course_title']}",
        organizationName="Governed AI Academy", issueYear=d.year, issueMonth=d.month,
        certUrl=f"{base_url()}/verify/{p['cert_id']}", certId=p["cert_id"]))


@app.get("/learn/certificate", response_class=HTMLResponse)
def my_certificate(request: Request):
    lr = need(request, "learner")
    con = db()
    ctx = learner_ctx(con, lr, "cert")
    row = con.execute("SELECT payload FROM certificates WHERE learner_id=?", (lr["id"],)).fetchone()
    passed, fin = ctx["passed"], ctx["fin"]
    if not row:
        try:
            c = certs.issue(lr["name"], "P1", COURSE_VERSION, date.today().isoformat(),
                            final_score=fin["score"] if fin else 0.0, modules_passed=len(passed),
                            identity_confirmed=bool(lr["first_login_at"]), seat_active=lr["company_id"] is not None)
        except certs.IneligibleError as ex:
            return render(request, "message.html", layout="app_base.html", heading="Not yet", badge="award",
                          eyebrow="Certificate", body=f"To get your certificate: {ex}.", cta_href="/learn",
                          cta_label="Back to my course", **ctx)
        payload = {k: getattr(c, k) for k in ("cert_id", "learner_name", "product", "course_title", "course_version",
                                              "issued_on", "statement")}
        con.execute("INSERT INTO certificates VALUES (?,?,?,?,?,NULL)",
                    (c.cert_id, lr["id"], json.dumps(payload), c.signature, now()))
        audit(con, f"learner:{lr['id']}", "certificate_issued", c.cert_id)
        con.commit()
        row = {"payload": json.dumps(payload)}
        ctx = learner_ctx(con, lr, "cert")
    p = json.loads(row["payload"])
    url = f"{base_url()}/verify/{p['cert_id']}"
    return render(request, "certificate.html", p=p, qr=qr_svg(url), verify_url=url, linkedin_url=linkedin_url(p),
                  final_pct=round(fin["score"] * 100) if fin else "–", **ctx)


@app.get("/verify", response_class=HTMLResponse)
def verify_form(request: Request, id: str = ""):
    if id.strip():
        return RedirectResponse(f"/verify/{id.strip().upper()}", status_code=303)
    return render(request, "verify.html", cert_id=None)


@app.get("/verify/{cert_id}", response_class=HTMLResponse)
def verify(request: Request, cert_id: str):
    con = db()
    row = con.execute("SELECT * FROM certificates WHERE cert_id=?", (cert_id,)).fetchone()
    if not row:
        return render(request, "verify.html", status_code=404, cert_id=cert_id, found=False)
    p = json.loads(row["payload"])
    c = certs.Certificate(**p, signature=row["signature"])
    ok, why = certs.verify(c, revoked={cert_id} if row["revoked_at"] else set())
    url = f"{base_url()}/verify/{cert_id}"
    return render(request, "verify.html", cert_id=cert_id, found=True, ok=ok, why=why, p=p, qr=qr_svg(url),
                  verify_url=url)


@app.get("/healthz", include_in_schema=False)
def healthz():
    db().execute("SELECT 1")
    return {"ok": True}
