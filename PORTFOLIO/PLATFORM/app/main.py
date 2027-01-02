"""Equality Consultation learning platform: one app for every certificate program.

Programs are registered in programs.json (see app/programs.py). A company buys seats in one or more
programs. Its admin enrols employees; each employee signs in with a personal link, studies the modules,
passes auto-graded quizzes and a final assessment (graded on the server, so answers never reach the
browser) and receives a Certificate of Completion that anyone can check at /verify/<id>.

Run locally (from PORTFOLIO/PLATFORM):
    pip install -r requirements.txt
    OWNER_KEY=change-me CERT_SIGNING_KEY=change-me uvicorn app.main:app --reload

Env vars:
    OWNER_KEY          secret for the owner console (/owner)
    CERT_SIGNING_KEY   HMAC key for certificates (keep forever; rotating breaks old verification)
    DB_PATH            SQLite file (default app/platform.db)
    BASE_URL           public URL of this app, used in links and QR codes (e.g. https://learn.equalityconsultation.com)
    SITE_URL           public URL of the main website (e.g. https://equalityconsultation.com); optional
    CONTACT_EMAIL      sales contact shown on the site (training@ in production)
    PRIVACY_EMAIL      address for privacy requests (privacy@); defaults to CONTACT_EMAIL
    POSTAL_ADDRESS     shown in email footers (required by CAN-SPAM before any marketing email)
    BRAND_NAME         default "Equality Consultation"
    PROGRAMS_FILE      program registry (default programs.json)
    STRIPE_SECRET_KEY      Stripe secret key; online checkout stays off until this and the next are set
    STRIPE_WEBHOOK_SECRET  signing secret of the Stripe webhook endpoint /stripe/webhook
    STRIPE_AUTOMATIC_TAX   "1" to let Stripe Tax add sales tax (needs Stripe Tax set up; see SALES_TAX_NOTE.md)
    WAITLIST_ON            "1" to show the waitlist form on programs that are not live yet
"""
from __future__ import annotations

import csv
import hashlib
import html
import hmac
import io
import json
import math
import random
import os
import re
import secrets
import sqlite3
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import base64
import urllib.error
import urllib.request
from urllib.parse import urlencode

from fastapi import BackgroundTasks, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jinja2 import ChoiceLoader, FileSystemLoader, PrefixLoader
from starlette.exceptions import HTTPException as StarletteHTTPException

import qrcode
import qrcode.image.svg

from . import certificates as certs
from . import mailer
from . import programs
from . import tutor

APP_DIR = Path(__file__).resolve().parent
BRAND = os.environ.get("BRAND_NAME", "Equality Consultation")
BRAND_TAGLINE = os.environ.get("BRAND_TAGLINE", "Compliance and technical training")
CONTACT = os.environ.get("CONTACT_EMAIL", "training@equalityconsultation.com")
PRIVACY_CONTACT = os.environ.get("PRIVACY_EMAIL", "") or CONTACT
POSTAL_ADDRESS = os.environ.get("POSTAL_ADDRESS", "")
SIGNIN_MINUTES = 30
PROGRAMS = programs.load_all()

SCHEMA = """
CREATE TABLE IF NOT EXISTS companies(id INTEGER PRIMARY KEY, name TEXT NOT NULL, admin_email TEXT NOT NULL,
  admin_token TEXT UNIQUE NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS company_programs(company_id INTEGER NOT NULL REFERENCES companies(id), program TEXT NOT NULL,
  seats INTEGER NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(company_id, program));
CREATE TABLE IF NOT EXISTS learners(id INTEGER PRIMARY KEY, company_id INTEGER REFERENCES companies(id),
  email TEXT NOT NULL, name TEXT NOT NULL, token TEXT UNIQUE NOT NULL, created_at TEXT NOT NULL,
  first_login_at TEXT, UNIQUE(company_id, email));
CREATE TABLE IF NOT EXISTS enrollments(learner_id INTEGER NOT NULL REFERENCES learners(id), program TEXT NOT NULL,
  created_at TEXT NOT NULL, PRIMARY KEY(learner_id, program));
CREATE TABLE IF NOT EXISTS module_results(learner_id INTEGER, program TEXT NOT NULL, module INTEGER, score REAL,
  passed INTEGER, at TEXT);
CREATE TABLE IF NOT EXISTS module_attempts(id INTEGER PRIMARY KEY, learner_id INTEGER, program TEXT NOT NULL,
  module INTEGER, items TEXT NOT NULL, started_at TEXT, submitted_at TEXT);
CREATE TABLE IF NOT EXISTS final_attempts(id INTEGER PRIMARY KEY, learner_id INTEGER, program TEXT NOT NULL,
  items TEXT NOT NULL, score REAL, passed INTEGER, started_at TEXT, submitted_at TEXT);
CREATE TABLE IF NOT EXISTS certificates(cert_id TEXT PRIMARY KEY, learner_id INTEGER, program TEXT NOT NULL,
  payload TEXT NOT NULL, signature TEXT NOT NULL, issued_at TEXT NOT NULL, revoked_at TEXT,
  UNIQUE(learner_id, program));
CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY, at TEXT, actor TEXT, action TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS exam_vouchers(id INTEGER PRIMARY KEY, program TEXT NOT NULL, code TEXT NOT NULL UNIQUE,
  added_at TEXT NOT NULL, learner_id INTEGER, assigned_at TEXT);
CREATE TABLE IF NOT EXISTS exam_status(learner_id INTEGER NOT NULL, program TEXT NOT NULL, status TEXT NOT NULL,
  updated_at TEXT NOT NULL, note TEXT, PRIMARY KEY(learner_id, program));
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, program TEXT NOT NULL, seats INTEGER NOT NULL,
  amount_cents INTEGER NOT NULL, company TEXT NOT NULL, admin_email TEXT NOT NULL, status TEXT NOT NULL,
  stripe_session TEXT UNIQUE, company_id INTEGER, created_at TEXT NOT NULL, paid_at TEXT, src TEXT);
CREATE TABLE IF NOT EXISTS waitlist(id INTEGER PRIMARY KEY, program TEXT NOT NULL, email TEXT NOT NULL,
  company TEXT, seats INTEGER, consent_at TEXT NOT NULL, removed_at TEXT, UNIQUE(program, email));
CREATE TABLE IF NOT EXISTS practice_attempts(id INTEGER PRIMARY KEY, learner_id INTEGER NOT NULL, program TEXT NOT NULL,
  kind TEXT NOT NULL, items TEXT NOT NULL, score REAL, started_at TEXT NOT NULL, deadline_at TEXT, submitted_at TEXT);
CREATE TABLE IF NOT EXISTS item_responses(learner_id INTEGER NOT NULL, program TEXT NOT NULL, kind TEXT NOT NULL,
  attempt_id INTEGER, item_id TEXT NOT NULL, correct INTEGER NOT NULL, at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS item_responses_learner ON item_responses(learner_id, program);
CREATE TABLE IF NOT EXISTS tutor_log(id INTEGER PRIMARY KEY, learner_id INTEGER NOT NULL, program TEXT NOT NULL,
  at TEXT NOT NULL, question TEXT NOT NULL, status TEXT NOT NULL, excerpts TEXT, answer TEXT);
CREATE TABLE IF NOT EXISTS login_links(token TEXT PRIMARY KEY, kind TEXT NOT NULL, subject_id INTEGER NOT NULL,
  email TEXT NOT NULL, created_at TEXT NOT NULL, expires_at TEXT NOT NULL, used_at TEXT);
CREATE TABLE IF NOT EXISTS page_views(day TEXT NOT NULL, path TEXT NOT NULL, src TEXT NOT NULL, n INTEGER NOT NULL,
  PRIMARY KEY(day, path, src));
""" + mailer.OUTBOX_SCHEMA


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def db() -> sqlite3.Connection:
    con = sqlite3.connect(os.environ.get("DB_PATH", str(APP_DIR / "platform.db")))
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    if "src" not in {r[1] for r in con.execute("PRAGMA table_info(orders)")}:
        try:
            con.execute("ALTER TABLE orders ADD COLUMN src TEXT")  # campaign tag of the link that led to the order
            con.commit()
        except sqlite3.OperationalError:
            pass  # another request added it first
    return con


def audit(con, actor, action, detail=""):
    con.execute("INSERT INTO audit_log(at, actor, action, detail) VALUES (?,?,?,?)", (now(), actor, action, detail))


def base_url() -> str:
    return os.environ.get("BASE_URL", "http://localhost:8000").rstrip("/")


def site_url() -> str:
    return os.environ.get("SITE_URL", "").rstrip("/")


app = FastAPI(title=BRAND, docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
for _p in PROGRAMS.values():
    if _p.worksheets.is_dir():
        app.mount(f"/files/{_p.slug}", StaticFiles(directory=_p.worksheets), name=f"files-{_p.slug}")
templates = Jinja2Templates(directory=APP_DIR / "templates")
templates.env.loader = ChoiceLoader([
    FileSystemLoader(APP_DIR / "templates"),
    PrefixLoader({p.slug: FileSystemLoader(p.content_dir / "course") for p in PROGRAMS.values()}),
])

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
ICONS["grid"] = '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>'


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


# LEARN prefixes links to the app (sign in, verify). It is "" here and the app's URL in the static site build.
# Legal pages (app/templates/legal/). Values in [brackets] are placeholders the owner must confirm; the pages show a
# "Draft" banner until LEGAL_FINAL=1 is set, after the owner and a lawyer have approved them.
LEGAL = dict(
    LEGAL_UPDATED=os.environ.get("LEGAL_UPDATED", "2026-12-03"),
    LEGAL_DRAFT=os.environ.get("LEGAL_FINAL", "") != "1",
    LEGAL_ENTITY=os.environ.get("LEGAL_ENTITY", "[company legal name, to confirm]"),
    LEGAL_STATE=os.environ.get("LEGAL_STATE", "[state of registration, to confirm]"),
    LEGAL_HOSTS=os.environ.get("LEGAL_HOSTS", "Railway and Cloudflare"),
    LEGAL_RETENTION=os.environ.get("LEGAL_RETENTION", "2 years"),
    REFUND_DAYS=os.environ.get("REFUND_DAYS", "14"),
    REFUND_MODULES=os.environ.get("REFUND_MODULES", "2"),
)
LEGAL_PAGES = ("terms", "privacy", "refunds")
templates.env.globals.update(**LEGAL)
templates.env.globals.update(ICONS=ICONS, SEAL_POINTS=_seal_points(), ASSET_V=_asset_version(), CONTACT=CONTACT, PRIVACY_CONTACT=PRIVACY_CONTACT,
                             POSTAL_ADDRESS=POSTAL_ADDRESS, BRAND=BRAND, BRAND_TAGLINE=BRAND_TAGLINE, LEARN="", STATIC="/static",
                             PROGRAM_LIST=list(PROGRAMS.values()))
templates.env.filters.update(initials=_initials, longdate=_longdate, option_order=programs.option_order)


def render(request: Request, name: str, status_code: int = 200, **ctx):
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)


def prog(slug: str) -> programs.Program:
    if slug not in PROGRAMS:
        raise HTTPException(404, "No such program.")
    return PROGRAMS[slug]


# ------------------------------------------------------------------ email
def _email(to, kind, subject, template, ref="", **ctx):
    ctx.update(subject=subject, base=base_url())
    html_ = templates.get_template(f"email/{template}.html").render(**ctx)
    text = re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", re.sub(r'<a href="([^"]+)"[^>]*>[^<]*</a>', r"\1", html_)))
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith(("{", "<!")))
    text = html.unescape(text)
    return lambda: mailer.send(db, to, kind, subject, html_, text, ref)


def invite_learner(bg: BackgroundTasks, learner, company_name, P: programs.Program):
    bg.add_task(_email(learner["email"], "invite", f"{company_name} enrolled you in {P.title}",
                       "invite_learner", ref=f"learner:{learner['id']}:{P.slug}", name=learner["name"].split()[0],
                       company=company_name, email=learner["email"], link=f"{base_url()}/login/{learner['token']}",
                       program=P, preheader="Your personal link to start the course."))


def invite_admin(bg: BackgroundTasks, company, programs_bought):
    bg.add_task(_email(company["admin_email"], "admin_invite", f"Your team dashboard for {company['name']}",
                       "invite_admin", ref=f"company:{company['id']}", company=company["name"],
                       programs_bought=programs_bought, email=company["admin_email"],
                       link=f"{base_url()}/login/{company['admin_token']}",
                       preheader="Add your team and track their progress."))


# ------------------------------------------------------------------ helpers
def qr_svg(url: str) -> str:
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, border=1)
    return re.sub(r"^<\?xml[^>]*>\s*", "", img.to_string(encoding="unicode"))


def hours_label(minutes: int) -> str:
    if minutes <= 0:
        return "0 min"
    h, m = divmod(minutes, 60)
    return f"{h} h {m} min" if h and m else f"{h} h" if h else f"{m} min"


def sample_cert(P: programs.Program) -> dict:
    return dict(learner_name="Alex Morgan", course_title=P.title, cert_id=f"{certs.PREFIX}-{P.code}-2026-SAMPLE",
                issued_on=date.today().isoformat(), course_version=P.public_version,
                statement="Sample certificate. It confirms course completion and assessment performance. "
                          "It is not a professional certification and is not accredited.")


# ------------------------------------------------------------------ auth
def current(request: Request):
    tok = request.cookies.get("ec")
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
    return hmac.new(os.environ.get("OWNER_KEY", "").encode(), b"ec-owner-session", hashlib.sha256).hexdigest()


def owner_session(request: Request) -> bool:
    v = request.cookies.get("ec_owner", "")
    return bool(os.environ.get("OWNER_KEY")) and bool(v) and secrets.compare_digest(v, owner_cookie_value())


def secure_cookies() -> bool:
    return base_url().startswith("https")


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    copy = {
        401: ("Sign in with your personal link", "Your company admin sends each learner a personal sign-in link. "
              "Open that link on this device, or request a new one from the sign-in page.", "lock"),
        403: ("Access denied", str(exc.detail or "You don't have access to this page."), "lock"),
        404: ("Page not found", str(exc.detail) if exc.detail and exc.detail != "Not Found" else
              "We couldn't find that page.", "search"),
    }
    heading, body, badge = copy.get(exc.status_code, ("Something needs attention", str(exc.detail), "info"))
    if exc.status_code == 401:
        body = f"{exc.detail} {body}"
    back = request.headers.get("referer") if exc.status_code == 400 else None
    cta = ("/signin", "Sign in") if exc.status_code == 401 else (back or "/", "Go back" if back else "Go to home page")
    return render(request, "message.html", status_code=exc.status_code, heading=heading, body=body, badge=badge,
                  tone="bad", eyebrow=f"Error {exc.status_code}", cta_href=cta[0], cta_label=cta[1])


# ------------------------------------------------------------------ visit counts
# Aggregate counts only (day, page, source): no IP, no cookie, no user agent stored.
BOT_RE = re.compile(r"bot|crawl|spider|slurp|preview|monitor|curl|wget|python|httpx|headless|sitecheck", re.I)


def view_source(request: Request) -> str:
    q = request.query_params
    src = q.get("src") or q.get("utm_source") or ""
    if not src:
        ref = request.headers.get("referer", "")
        host = re.sub(r"^https?://(www\.)?", "", ref).split("/")[0].lower()
        src = "" if (not host or host.endswith("equalityconsultation.com")) else host
    src = re.sub(r"[^a-z0-9.-]", "", src.lower())[:40]
    return src or "direct"


def link_src(request: Request) -> str:
    """The src= tag from the link the visitor followed (not the referrer), safe to carry to the buy page."""
    q = request.query_params
    return re.sub(r"[^a-z0-9.-]", "", (q.get("src") or q.get("utm_source") or "").lower())[:40]


def count_view(request: Request, path: str):
    if BOT_RE.search(request.headers.get("user-agent", "")):
        return
    try:
        con = db()
        con.execute("INSERT INTO page_views(day, path, src, n) VALUES (?,?,?,1) "
                    "ON CONFLICT(day, path, src) DO UPDATE SET n = n + 1",
                    (now()[:10], path, view_source(request)))
        con.commit()
    except sqlite3.Error:
        pass  # counting must never break a page


# ------------------------------------------------------------------ public pages
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    count_view(request, "/")
    return render(request, "home.html", **home_ctx())


@app.get("/robots.txt")
def robots_txt():
    body = ("User-agent: *\nDisallow: /owner\nDisallow: /admin\nDisallow: /learn\nDisallow: /signin\n"
            "Disallow: /stripe\n" + f"Sitemap: {base_url()}/sitemap.xml\n")
    return Response(body, media_type="text/plain")


@app.get("/sitemap.xml")
def sitemap_xml():
    paths = ["/"] + [f"/{p.slug}" for p in PROGRAMS.values() if p.status == "live"] + \
            [f"/{p.slug}/buy" for p in PROGRAMS.values() if p.status == "live" and checkout_on(p)] + \
            ["/help", "/verify"] + [f"/legal/{n}" for n in LEGAL_PAGES]
    urls = "".join(f"<url><loc>{base_url()}{u}</loc></url>" for u in paths)
    return Response('<?xml version="1.0" encoding="UTF-8"?>'
                    f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
                    media_type="application/xml")


FAVICON_SVG = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='9' "
               "fill='#0b6e5b'/><path d='m11 16.5 3.5 3.5 6.5-7' fill='none' stroke='white' stroke-width='3' "
               "stroke-linecap='round' stroke-linejoin='round'/></svg>")


@app.get("/favicon.ico")
def favicon():
    return Response(FAVICON_SVG, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


def home_ctx() -> dict:
    first = next(iter(PROGRAMS.values()))
    return dict(hero_cert=sample_cert(first), hero_P=first,
                total_items=sum(len(p.bank) for p in PROGRAMS.values()))


def program_page_ctx(P: programs.Program) -> dict:
    return dict(P=P, modules=P.modules, total_hours=P.total_hours, sample_cert=sample_cert(P))


def program_template(P: programs.Program) -> str:
    return f"{P.slug}/landing.html" if P.landing.exists() else "program.html"


@app.get("/signin", response_class=HTMLResponse)
def signin(request: Request):
    return render(request, "signin.html", sent=False)


@app.post("/signin", response_class=HTMLResponse)
def signin_request(request: Request, bg: BackgroundTasks, email: str = Form(...)):
    email = email.strip().lower()
    con = db()
    since = datetime.fromtimestamp(datetime.now(timezone.utc).timestamp() - 15 * 60, timezone.utc)
    recent = con.execute("SELECT COUNT(*) FROM outbox WHERE to_email=? AND kind='signin' AND at>?",
                         (email, since.isoformat(timespec="seconds"))).fetchone()[0]
    accounts = []
    if EMAIL_RE.match(email) and recent < 3:
        found = [("learner", r["id"], f"Courses at {r['cname']}", "Sign in to your courses") for r in con.execute(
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
        bg.add_task(_email(email, "signin", f"Your {BRAND} sign-in link", "signin", minutes=SIGNIN_MINUTES,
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
    resp.set_cookie("ec", token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 180, secure=secure_cookies())
    return resp


@app.get("/logout")
def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("ec")
    return resp


# ------------------------------------------------------------------ owner console
def company_programs(con, cid):
    return [dict(r, P=PROGRAMS[r["program"]]) for r in con.execute(
        "SELECT * FROM company_programs WHERE company_id=? ORDER BY created_at", (cid,)) if r["program"] in PROGRAMS]


def seats_used(con, cid, slug):
    return con.execute("SELECT COUNT(*) FROM enrollments e JOIN learners l ON l.id=e.learner_id "
                       "WHERE l.company_id=? AND e.program=?", (cid, slug)).fetchone()[0]


def owner_page(request: Request, created=None):
    con = db()
    companies = []
    for c in con.execute("SELECT * FROM companies ORDER BY created_at DESC"):
        progs = []
        for cp in company_programs(con, c["id"]):
            certified = con.execute("SELECT COUNT(*) FROM certificates ce JOIN learners l ON l.id=ce.learner_id "
                                    "WHERE l.company_id=? AND ce.program=? AND ce.revoked_at IS NULL",
                                    (c["id"], cp["program"])).fetchone()[0]
            progs.append(dict(cp, used=seats_used(con, c["id"], cp["program"]), certified=certified))
        companies.append(dict(c, progs=progs, link=f"{base_url()}/login/{c['admin_token']}"))
    return render(request, "owner.html", authed=True, companies=companies, created=created,
                  email_on=mailer.enabled(), programs=list(PROGRAMS.values()))


def need_owner(request: Request, key: str = ""):
    if not (owner_session(request) or owner_ok(key)):
        raise HTTPException(403, "Wrong owner key.")


@app.get("/owner", response_class=HTMLResponse)
def owner_form(request: Request):
    if owner_session(request):
        return owner_page(request)
    return render(request, "owner.html", authed=False)


def _with_owner_cookie(resp):
    resp.set_cookie("ec_owner", owner_cookie_value(), httponly=True, samesite="strict", max_age=60 * 60 * 12,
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
    resp.delete_cookie("ec_owner")
    return resp


def create_company(con, bg: BackgroundTasks, name: str, admin_email: str, P: programs.Program, seats: int, actor: str):
    """Create a customer company with seats in one program, commit, and email its admin a dashboard link."""
    cur = con.execute("INSERT INTO companies(name, admin_email, admin_token, created_at) VALUES (?,?,?,?)",
                      (name.strip(), admin_email.strip().lower(), secrets.token_urlsafe(32), now()))
    con.execute("INSERT INTO company_programs VALUES (?,?,?,?)", (cur.lastrowid, P.slug, seats, now()))
    audit(con, actor, "create_company", f"{name} {P.slug} seats={seats}")
    con.commit()
    company = con.execute("SELECT * FROM companies WHERE id=?", (cur.lastrowid,)).fetchone()
    invite_admin(bg, company, [dict(title=P.title, seats=seats)])
    return company


@app.post("/owner/companies", response_class=HTMLResponse)
def owner_create(request: Request, bg: BackgroundTasks, name: str = Form(...), admin_email: str = Form(...),
                 seats: int = Form(...), program: str = Form(""), key: str = Form("")):
    need_owner(request, key)
    program = program or next(iter(PROGRAMS))
    P = prog(program)
    if seats < 1:
        raise HTTPException(400, "Seats must be at least 1.")
    con = db()
    company = create_company(con, bg, name, admin_email, P, seats, "owner")
    tok = company["admin_token"]
    created = dict(name=name.strip(), seats=seats, program=P.title, admin_email=admin_email.strip().lower(),
                   link=f"{base_url()}/login/{tok}", emailed=mailer.enabled())
    return _with_owner_cookie(owner_page(request, created))


@app.post("/owner/companies/{cid}/programs")
def owner_set_program(request: Request, cid: int, program: str = Form(...), seats: int = Form(...), key: str = Form("")):
    """Add a program to a company, or change its seat count."""
    need_owner(request, key)
    P = prog(program)
    con = db()
    if not con.execute("SELECT 1 FROM companies WHERE id=?", (cid,)).fetchone():
        raise HTTPException(404, "No such company.")
    if seats < seats_used(con, cid, P.slug):
        raise HTTPException(400, "Seats can't be lower than the number of learners already enrolled.")
    con.execute("INSERT INTO company_programs VALUES (?,?,?,?) ON CONFLICT(company_id, program) "
                "DO UPDATE SET seats=excluded.seats", (cid, P.slug, seats, now()))
    audit(con, "owner", "set_program_seats", f"company={cid} {P.slug} seats={seats}")
    con.commit()
    return _with_owner_cookie(RedirectResponse("/owner", status_code=303))


# ------------------------------------------------------------------ learner status
def learner_status(con, lid, slug):
    passed = {r["module"] for r in con.execute(
        "SELECT module FROM module_results WHERE learner_id=? AND program=? AND passed=1", (lid, slug))}
    fin = con.execute("SELECT score FROM final_attempts WHERE learner_id=? AND program=? AND passed=1 "
                      "ORDER BY score DESC LIMIT 1", (lid, slug)).fetchone()
    cert = con.execute("SELECT cert_id, issued_at FROM certificates WHERE learner_id=? AND program=? "
                       "AND revoked_at IS NULL", (lid, slug)).fetchone()
    return passed, fin, cert


def enrolled(con, lid):
    return [PROGRAMS[r["program"]] for r in con.execute(
        "SELECT program FROM enrollments WHERE learner_id=? ORDER BY created_at", (lid,)) if r["program"] in PROGRAMS]


def learner_ctx(con, lr, P: programs.Program, current_key):
    """Sidebar and progress data shared by every learner page."""
    best = {r["module"]: r["best"] for r in con.execute(
        "SELECT module, MAX(score) best FROM module_results WHERE learner_id=? AND program=? GROUP BY module",
        (lr["id"], P.slug))}
    passed, fin, cert = learner_status(con, lr["id"], P.slug)
    nav = [dict(m, passed=m["n"] in passed, best=best.get(m["n"])) for m in P.modules]
    return dict(role="learner", P=P, current=current_key, nav_modules=nav, final_passed=bool(fin),
                home_href=P.base, user_name=lr["name"], user_sub="Learner", passed=passed, fin=fin, cert=cert,
                best=best, other_programs=[q for q in enrolled(con, lr["id"]) if q.slug != P.slug])


def access_ends(enrolled_at: str, P: programs.Program) -> date:
    return (datetime.fromisoformat(enrolled_at) + timedelta(days=P.access_days)).date()


def need_enrolled(request: Request, slug: str, allow_expired: bool = False):
    """The signed-in learner and the program, if they hold a seat. After the access period (from enrolment) only
    the certificate and exam-step pages stay open; certificates stay valid and verifiable."""
    lr = need(request, "learner")
    P = prog(slug)
    row = db().execute("SELECT created_at FROM enrollments WHERE learner_id=? AND program=?", (lr["id"], slug)).fetchone()
    if not row:
        raise HTTPException(403, "You're not enrolled in this program. Ask your company admin for a seat.")
    ends = access_ends(row["created_at"], P)
    if not allow_expired and date.today() >= ends:
        raise HTTPException(403, f"Your {P.access_period} of access to {P.title} ended on {ends:%d %B %Y}. Any "
                                 "certificate you earned stays valid and verifiable. To study again, ask your company "
                                 "admin for a new seat.")
    return lr, P


# ------------------------------------------------------------------ company admin
def admin_program(con, co, slug):
    progs = company_programs(con, co["id"])
    if not progs:
        raise HTTPException(403, "Your company has no programs yet. Contact us to buy seats.")
    cp = next((x for x in progs if x["program"] == slug), progs[0])
    return progs, cp, cp["P"]


@app.get("/admin", response_class=HTMLResponse)
def admin(request: Request, program: str = "", added: int | None = None, skipped: int | None = None,
          resent: int | None = None):
    co = need(request, "admin")
    con = db()
    progs, cp, P = admin_program(con, co, program)
    rows, finals = [], []
    for r in con.execute("SELECT l.* FROM learners l JOIN enrollments e ON e.learner_id=l.id "
                         "WHERE l.company_id=? AND e.program=? ORDER BY l.name", (co["id"], P.slug)).fetchall():
        passed, fin, cert = learner_status(con, r["id"], P.slug)
        if fin:
            finals.append(fin["score"])
        inv = con.execute("SELECT at, status FROM outbox WHERE ref=? AND kind='invite' ORDER BY id DESC LIMIT 1",
                          (f"learner:{r['id']}:{P.slug}",)).fetchone()
        rows.append(dict(id=r["id"], invite=dict(inv) if inv else None, name=r["name"], email=r["email"],
                         passed=len(passed), signed_in=bool(r["first_login_at"]),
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
        flash = f"Added {added} learner{'s' if added != 1 else ''} to {P.title}."
        if added and mailer.enabled():
            flash += " Each one has been emailed their sign-in link."
        if skipped:
            flash += f" Skipped {skipped} line{'s' if skipped != 1 else ''} (already enrolled, invalid, or no seats left)."
    if resent:
        flash = "Invite sent again." if mailer.enabled() else "Email sending is off, so nothing was sent. Copy the link instead."
    return render(request, "admin.html", role="admin", email_on=mailer.enabled(), co=co, seats=cp["seats"], P=P,
                  progs=progs, rows=rows, used=used, k=k, flash=flash, user_name=co["name"],
                  user_sub="Company admin", home_href="/admin")


EMAIL_RE = re.compile(r"^[^@\s,<>]+@[^@\s,<>]+\.[^@\s,<>]+$")


def _enroll(con, co, name, email, P):
    """Add a learner to the company if new, then enrol them in P. Returns the learner row, or None if the
    input is invalid or they are already enrolled."""
    email = email.strip().lower()
    name = name.strip()
    if not name or not EMAIL_RE.match(email):
        return None
    row = con.execute("SELECT * FROM learners WHERE company_id=? AND email=?", (co["id"], email)).fetchone()
    if not row:
        cur = con.execute("INSERT INTO learners(company_id, email, name, token, created_at) VALUES (?,?,?,?,?)",
                          (co["id"], email, name, secrets.token_urlsafe(32), now()))
        row = con.execute("SELECT * FROM learners WHERE id=?", (cur.lastrowid,)).fetchone()
    try:
        con.execute("INSERT INTO enrollments VALUES (?,?,?)", (row["id"], P.slug, now()))
    except sqlite3.IntegrityError:
        return None
    audit(con, f"admin:{co['id']}", "enroll", f"{email} {P.slug}")
    return row


def _admin_back(P, **q):
    return RedirectResponse(f"/admin?{urlencode(dict(program=P.slug, **q))}", status_code=303)


@app.post("/admin/learners")
def admin_add(request: Request, bg: BackgroundTasks, name: str = Form(...), email: str = Form(...),
              program: str = Form("")):
    co = need(request, "admin")
    con = db()
    _, cp, P = admin_program(con, co, program)
    if seats_used(con, co["id"], P.slug) >= cp["seats"]:
        raise HTTPException(400, f"All {P.title} seats are used.")
    if not EMAIL_RE.match(email.strip()):
        raise HTTPException(400, "That email address doesn't look right.")
    row = _enroll(con, co, name, email, P)
    if not row:
        raise HTTPException(400, f"That person is already enrolled in {P.title}.")
    con.commit()
    invite_learner(bg, row, co["name"], P)
    return _admin_back(P, added=1)


@app.post("/admin/learners/bulk")
def admin_add_bulk(request: Request, bg: BackgroundTasks, lines: str = Form(...), program: str = Form("")):
    co = need(request, "admin")
    con = db()
    _, cp, P = admin_program(con, co, program)
    used = seats_used(con, co["id"], P.slug)
    added = skipped = 0
    new_rows = []
    for line in lines.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^(.*?)[\s,;\t]*<?([^\s,;<>]+@[^\s,;<>]+)>?$", line)
        row = None if not m or used >= cp["seats"] else _enroll(con, co, m.group(1).strip(" ,;\t\"'"), m.group(2), P)
        if not row:
            skipped += 1
            continue
        new_rows.append(row)
        added += 1
        used += 1
    con.commit()
    for row in new_rows:
        invite_learner(bg, row, co["name"], P)
    return _admin_back(P, added=added, skipped=skipped)


@app.post("/admin/learners/{lid}/invite")
def admin_resend(request: Request, bg: BackgroundTasks, lid: int, program: str = Form("")):
    co = need(request, "admin")
    con = db()
    _, _, P = admin_program(con, co, program)
    row = con.execute("SELECT l.* FROM learners l JOIN enrollments e ON e.learner_id=l.id "
                      "WHERE l.id=? AND l.company_id=? AND e.program=?", (lid, co["id"], P.slug)).fetchone()
    if not row:
        raise HTTPException(404, "No such learner.")
    invite_learner(bg, row, co["name"], P)
    return _admin_back(P, resent=1)


def report_rows(con, co, P):
    """One dict per enrolled learner: the data behind the CSV and the printable completion report."""
    rows = []
    for r in con.execute("SELECT l.* FROM learners l JOIN enrollments e ON e.learner_id=l.id "
                         "WHERE l.company_id=? AND e.program=? ORDER BY l.name", (co["id"], P.slug)):
        passed, fin, cert = learner_status(con, r["id"], P.slug)
        issued = cert["issued_at"][:10] if cert else ""
        ex = exam_status(con, r["id"], P.slug)
        rows.append(dict(name=r["name"], email=r["email"], signed_in=bool(r["first_login_at"]),
                         modules_passed=len(passed), final_passed=bool(fin),
                         final_score=round(fin["score"] * 100) if fin else None,
                         cert_id=cert["cert_id"] if cert else "", issued=issued,
                         refresh_due=f"{int(issued[:4]) + 1}{issued[4:]}" if issued else "",
                         exam=EXAM_STATUSES.get(ex["status"], "") if ex else ""))
    return rows


@app.get("/admin/report.csv")
def admin_report(request: Request, program: str = ""):
    co = need(request, "admin")
    con = db()
    progs, _, _ = admin_program(con, co, program)
    selected = [cp["P"] for cp in progs if not program or cp["program"] == program]
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["program", "name", "email", "modules_passed", "modules_total", "final_passed", "final_score",
                "certificate_id", "certificate_issued", "course_version", "refresh_due", "external_exam"])
    for P in selected:
        for r in report_rows(con, co, P):
            w.writerow([P.title, r["name"], r["email"], r["modules_passed"], P.n_modules, r["final_passed"],
                        "" if r["final_score"] is None else r["final_score"], r["cert_id"], r["issued"],
                        P.version, r["refresh_due"], r["exam"]])
    return Response(out.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="completion-report-{date.today()}.csv"'})


def completion_report_ctx(con, co, cp, P) -> dict:
    """Everything the printable completion report shows for one company and program."""
    rows = report_rows(con, co, P)
    done = [r for r in rows if r["cert_id"]]
    scores = [r["final_score"] for r in rows if r["final_score"] is not None]
    k = dict(enrolled=len(rows), seats=cp["seats"], signed_in=sum(r["signed_in"] for r in rows), completed=len(done),
             in_progress=sum(1 for r in rows if r["modules_passed"] and not r["cert_id"]),
             not_started=sum(1 for r in rows if not r["modules_passed"] and not r["cert_id"]),
             rate=round(len(done) / len(rows) * 100) if rows else 0,
             avg_final=round(sum(scores) / len(scores)) if scores else None)
    return dict(co=co, P=P, rows=rows, k=k, generated=date.today().isoformat(), verify_base=f"{base_url()}/verify",
                bank_size=len(P.bank))


@app.get("/admin/report", response_class=HTMLResponse)
def admin_report_page(request: Request, program: str = ""):
    """Printable completion report (save as PDF from the browser) that a company can file as training evidence."""
    co = need(request, "admin")
    con = db()
    _, cp, P = admin_program(con, co, program)
    return render(request, "report.html", **completion_report_ctx(con, co, cp, P))


# ------------------------------------------------------------------ learner
async def answers(request: Request, ids):
    form = await request.form()
    return {i: sorted(form.getlist(i)) for i in ids}


def grade(P, ans):
    items = [dict(q=P.bank[i], given=a, ok=a == sorted(P.bank[i]["correct"])) for i, a in ans.items()]
    right = sum(r["ok"] for r in items)
    return (right / len(items) if items else 0.0), right, items


@app.get("/learn", response_class=HTMLResponse)
def learn_home(request: Request):
    lr = need(request, "learner")
    con = db()
    mine = enrolled(con, lr["id"])
    if len(mine) == 1:
        return RedirectResponse(mine[0].base, status_code=303)
    cards = []
    for P in mine:
        passed, fin, cert = learner_status(con, lr["id"], P.slug)
        cards.append(dict(P=P, passed=len(passed), done=bool(fin), progress=(len(passed) + bool(fin)) / (P.n_modules + 1)))
    return render(request, "learn_home.html", role="learner", cards=cards, learner=lr, user_name=lr["name"],
                  user_sub="Learner", home_href="/learn", nav_modules=[], P=None)


@app.get("/learn/{slug}", response_class=HTMLResponse)
def learn(request: Request, slug: str):
    lr, P = need_enrolled(request, slug)
    con = db()
    ctx = learner_ctx(con, lr, P, "home")
    passed, fin = ctx["passed"], ctx["fin"]
    remaining = sum(m["minutes"] for m in P.modules if m["n"] not in passed)
    if fin:
        nxt = dict(eyebrow="Course complete", title="Your certificate is ready",
                   sub="View, print or share it, or add it to LinkedIn.", href=f"{P.base}/certificate",
                   cta="View certificate")
    elif len(passed) == P.n_modules:
        nxt = dict(eyebrow="All modules passed", title="Take the final assessment",
                   sub=f"{P.final_items} questions from across the course. Pass mark {P.pass_pct}%.",
                   href=f"{P.base}/final", cta="Start final")
    else:
        m = P.mod[min(set(P.mod) - passed)]
        started = m["n"] in ctx["best"]
        nxt = dict(eyebrow=f"{'Continue' if passed or started else 'Start here'} · Module {m['n']}", title=m["title"],
                   sub=f"{m['minutes']} min read, then a short quiz.", href=f"{P.base}/module/{m['n']}",
                   cta="Continue" if passed or started else "Start module")
    bests = [ctx["best"][n] for n in passed]
    progress = (len(passed) + (1 if fin else 0)) / (P.n_modules + 1)
    return render(request, "dashboard.html", learner=lr, next=nxt, passed_count=len(passed), progress=progress,
                  remaining_label=hours_label(remaining),
                  avg_label=f"{round(sum(bests) / len(bests) * 100)}%" if bests else "–",
                  final_pct=round(fin["score"] * 100) if fin else None, **ctx)


@app.get("/learn/{slug}/module/{n}", response_class=HTMLResponse)
def module(slug: str, n: int, request: Request):
    lr, P = need_enrolled(request, slug)
    if n not in P.mod:
        raise HTTPException(404, "No such module.")
    ctx = learner_ctx(db(), lr, P, n)
    m = next(x for x in ctx["nav_modules"] if x["n"] == n)
    return render(request, "lesson.html", m=m, lesson_html=m["html"], toc=m["toc"], cites=m["cites"], **ctx)


@app.get("/learn/{slug}/module/{n}/quiz", response_class=HTMLResponse)
def module_quiz(slug: str, n: int, request: Request):
    lr, P = need_enrolled(request, slug)
    if n not in P.mod:
        raise HTTPException(404, "No such module.")
    qs = P.draw_module_quiz(n)
    con = db()
    cur = con.execute("INSERT INTO module_attempts(learner_id, program, module, items, started_at) VALUES (?,?,?,?,?)",
                      (lr["id"], P.slug, n, json.dumps([q["id"] for q in qs]), now()))
    con.commit()
    ctx = learner_ctx(con, lr, P, n)
    return render(request, "quiz.html", items=qs, action=f"{P.base}/module/{n}/quiz/{cur.lastrowid}", intro=False,
                  eyebrow=f"Module {n} quiz · pass mark {P.pass_pct}%", heading=P.mod[n]["title"],
                  crumb=f"Module {n} quiz", submit_label="Submit answers", **ctx)


@app.post("/learn/{slug}/module/{n}/quiz/{attempt_id}", response_class=HTMLResponse)
async def module_submit(slug: str, n: int, attempt_id: int, request: Request):
    lr, P = need_enrolled(request, slug)
    if n not in P.mod:
        raise HTTPException(404, "No such module.")
    con = db()
    att = con.execute("SELECT * FROM module_attempts WHERE id=? AND learner_id=? AND program=? AND module=? "
                      "AND submitted_at IS NULL", (attempt_id, lr["id"], P.slug, n)).fetchone()
    if not att:
        raise HTTPException(400, "This quiz was already submitted. Start a new attempt.")
    ans = await answers(request, json.loads(att["items"]))
    pct, right, items = grade(P, ans)
    ok = pct >= P.pass_mark
    con.execute("UPDATE module_attempts SET submitted_at=? WHERE id=?", (now(), attempt_id))
    con.execute("INSERT INTO module_results VALUES (?,?,?,?,?,?)", (lr["id"], P.slug, n, pct, int(ok), now()))
    record_responses(con, lr["id"], P.slug, "module", attempt_id, items)
    con.commit()
    ctx = learner_ctx(con, lr, P, n)
    all_done = len(ctx["passed"]) == P.n_modules
    if ok:
        nxt = (f"{P.base}/final", "Go to the final assessment") if all_done else (
            f"{P.base}/module/{min(set(P.mod) - ctx['passed'])}", "Next module")
        headline, sub = f"Module {n} passed.", ("All modules done. The final assessment is unlocked."
                                                 if all_done else "Nice work. Review anything you missed, then keep going.")
    else:
        nxt = (f"{P.base}/module/{n}/quiz", "Retake the quiz")
        headline, sub = "Not quite there yet.", (f"You need {P.pass_pct}% to pass. Review the lesson and the "
                                                 "explanations below, then try again.")
    return render(request, "result.html", pct=pct, right=right, total=len(items), ok=ok, pass_label="Module passed",
                  headline=headline, sub=sub, next_href=nxt[0], next_label=nxt[1],
                  back_href=f"{P.base}/module/{n}", back_label="Back to the lesson", review_items=items,
                  crumb=f"Module {n} result", **ctx)


@app.get("/learn/{slug}/final", response_class=HTMLResponse)
def final(slug: str, request: Request):
    lr, P = need_enrolled(request, slug)
    con = db()
    ctx = learner_ctx(con, lr, P, "final")
    if len(ctx["passed"]) < P.n_modules:
        left = P.n_modules - len(ctx["passed"])
        return render(request, "message.html", layout="app_base.html", heading=f"Pass all {P.n_modules} modules first",
                      badge="lock", eyebrow="Final assessment",
                      body=f"You have passed {len(ctx['passed'])} of {P.n_modules} modules. {left} to go, then the final unlocks.",
                      cta_href=P.base, cta_label="Back to my course", **ctx)
    items = P.draw_final()
    cur = con.execute("INSERT INTO final_attempts(learner_id, program, items, started_at) VALUES (?,?,?,?)",
                      (lr["id"], P.slug, json.dumps(items), now()))
    con.commit()
    return render(request, "quiz.html", items=[P.bank[i] for i in items], action=f"{P.base}/final/{cur.lastrowid}",
                  intro=True, eyebrow=f"Final assessment · {len(items)} questions", heading=P.title,
                  crumb="Final assessment", submit_label="Submit final assessment", **ctx)


@app.post("/learn/{slug}/final/{attempt_id}", response_class=HTMLResponse)
async def final_submit(slug: str, attempt_id: int, request: Request):
    lr, P = need_enrolled(request, slug)
    con = db()
    att = con.execute("SELECT * FROM final_attempts WHERE id=? AND learner_id=? AND program=? AND submitted_at IS NULL",
                      (attempt_id, lr["id"], P.slug)).fetchone()
    if not att:
        raise HTTPException(400, "This attempt was already submitted. Start a new one.")
    ans = await answers(request, json.loads(att["items"]))
    pct, right, items = grade(P, ans)
    ok = pct >= P.pass_mark
    con.execute("UPDATE final_attempts SET score=?, passed=?, submitted_at=? WHERE id=?", (pct, int(ok), now(), attempt_id))
    record_responses(con, lr["id"], P.slug, "final", attempt_id, items)
    con.commit()
    ctx = learner_ctx(con, lr, P, "final")
    if ok:
        nxt, headline, sub = (f"{P.base}/certificate", "Get your certificate"), "You passed the final assessment.", \
            "Your certificate is ready. It has its own ID and can be checked by anyone."
    else:
        nxt, headline, sub = (f"{P.base}/final", "Try a new set of questions"), "Not passed this time.", \
            f"You need {P.pass_pct}%. Review the explanations below. A new attempt draws different questions."
    return render(request, "result.html", pct=pct, right=right, total=len(items), ok=ok, pass_label="Passed",
                  headline=headline, sub=sub, next_href=nxt[0], next_label=nxt[1], back_href=P.base,
                  back_label="Back to my course", review_items=items, crumb="Final result", **ctx)


# ------------------------------------------------------------------ practice, timed simulation, progress analytics
# Practice never counts towards completion: it only feeds the learner's own analytics and study plan.
PRACTICE_SIZES = (10, 20)
WEAK_MIN_ANSWERS = 3  # a topic needs this many answers before we call it weak or strong


def record_responses(con, lid, slug, kind, attempt_id, items):
    at = now()
    con.executemany("INSERT INTO item_responses VALUES (?,?,?,?,?,?,?)",
                    [(lid, slug, kind, attempt_id, r["q"]["id"], int(r["ok"]), at) for r in items])


def module_of(q) -> int:
    return int(q["objective"][2:].split(".")[0])


def learner_analytics(con, lid, P: programs.Program) -> dict:
    """Accuracy per topic (module + question category), weak areas, and a study plan. Uses every graded answer."""
    topics = {}
    for r in con.execute("SELECT item_id, correct FROM item_responses WHERE learner_id=? AND program=?", (lid, P.slug)):
        q = P.bank.get(r["item_id"])
        if not q:
            continue  # item retired from the bank since it was answered
        t = topics.setdefault((module_of(q), q["category"]), dict(n=module_of(q), category=q["category"], seen=0, right=0))
        t["seen"] += 1
        t["right"] += r["correct"]
    rows = sorted(topics.values(), key=lambda t: (t["n"], t["category"]))
    for t in rows:
        t["pct"] = round(t["right"] / t["seen"] * 100)
        t["title"] = P.mod[t["n"]]["title"] if t["n"] in P.mod else f"Module {t['n']}"
    rated = [t for t in rows if t["seen"] >= WEAK_MIN_ANSWERS]
    weak = sorted([t for t in rated if t["pct"] < P.pass_pct], key=lambda t: (t["pct"], -t["seen"]))
    strong = [t for t in rated if t["pct"] >= 90]
    passed, fin, _ = learner_status(con, lid, P.slug)
    sims = con.execute("SELECT score FROM practice_attempts WHERE learner_id=? AND program=? AND kind='timed' "
                       "AND submitted_at IS NOT NULL ORDER BY id DESC LIMIT 3", (lid, P.slug)).fetchall()
    last_final = con.execute("SELECT score, passed FROM final_attempts WHERE learner_id=? AND program=? "
                             "AND submitted_at IS NOT NULL ORDER BY id DESC LIMIT 1", (lid, P.slug)).fetchone()
    plan = []
    for t in weak[:5]:
        plan.append(dict(text=f"Re-read Module {t['n']} ({t['title']}), focusing on {t['category'].lower()}: "
                              f"{t['right']} of {t['seen']} right so far ({t['pct']}%).",
                         href=f"{P.base}/module/{t['n']}", cta="Open the lesson"))
    if weak:
        plan.append(dict(text="Then take a practice set on your weak areas to check the gap has closed.",
                         href=f"{P.base}/practice", cta="Practice weak areas"))
    for m in P.modules:
        if m["n"] not in passed and not any(t["n"] == m["n"] for t in weak[:5]):
            plan.append(dict(text=f"Pass Module {m['n']}: {m['title']} ({m['minutes']} min read, then the quiz).",
                             href=f"{P.base}/module/{m['n']}", cta="Start"))
    if len(passed) == P.n_modules and not fin:
        sim_ok = len(sims) >= 2 and all(r["score"] >= P.pass_mark for r in sims[:2])
        plan.append(dict(text=("Your last two timed simulations were at or above the pass mark. You may be ready for "
                               "the final assessment." if sim_ok else
                               f"Take a timed simulation of the final ({P.final_items} questions). We suggest waiting "
                               "until two simulations in a row reach the pass mark before you attempt the final."),
                         href=f"{P.base}/final" if sim_ok else f"{P.base}/practice",
                         cta="Go to the final" if sim_ok else "Take a timed simulation"))
    retake = None
    if last_final and not last_final["passed"]:
        retake = ("Your last final attempt did not reach the pass mark. Work through the weak areas above first, then "
                  "take a timed simulation. A new final attempt draws different questions.")
    answered = sum(t["seen"] for t in rows)
    return dict(topics=rows, weak=weak, strong=strong, plan=plan, retake=retake, answered=answered,
                overall=round(sum(t["right"] for t in rows) / answered * 100) if answered else None,
                sims=[round(r["score"] * 100) for r in sims], min_answers=WEAK_MIN_ANSWERS)


def weak_item_pool(con, lid, P):
    weak = learner_analytics(con, lid, P)["weak"]
    keys = {(t["n"], t["category"]) for t in weak}
    return [q for q in P.bank.values() if (module_of(q), q["category"]) in keys and q["id"] not in P.diagnostic]


@app.get("/learn/{slug}/progress", response_class=HTMLResponse)
def progress_page(request: Request, slug: str):
    lr, P = need_enrolled(request, slug)
    con = db()
    ctx = learner_ctx(con, lr, P, "progress")
    return render(request, "progress.html", A=learner_analytics(con, lr["id"], P), **ctx)


@app.get("/learn/{slug}/practice", response_class=HTMLResponse)
def practice_page(request: Request, slug: str):
    lr, P = need_enrolled(request, slug)
    con = db()
    ctx = learner_ctx(con, lr, P, "practice")
    return render(request, "practice.html", sizes=PRACTICE_SIZES, n_weak=len(weak_item_pool(con, lr["id"], P)),
                  sim_minutes=P.sim_minutes, **ctx)


@app.post("/learn/{slug}/practice", response_class=HTMLResponse)
async def practice_start(request: Request, slug: str):
    lr, P = need_enrolled(request, slug)
    form = await request.form()
    mode = form.get("mode", "practice")
    con = db()
    deadline = None
    if mode == "timed":
        ids = P.draw_final()
        deadline = (datetime.now(timezone.utc) + timedelta(minutes=P.sim_minutes)).isoformat(timespec="seconds")
        eyebrow = f"Timed simulation · {len(ids)} questions · {P.sim_minutes} minutes · does not count"
    else:
        size = int(form.get("size") or PRACTICE_SIZES[0])
        size = size if size in PRACTICE_SIZES else PRACTICE_SIZES[0]
        if mode == "weak":
            pool = weak_item_pool(con, lr["id"], P)
            if not pool:
                return RedirectResponse(f"{P.base}/practice", status_code=303)
        else:
            n = int(form.get("module") or 0)
            pool = P.module_items(n) if n in P.mod else [q for m in P.modules for q in P.module_items(m["n"])]
        qs = programs.spread(pool, min(size, len(pool)))
        random.shuffle(qs)
        ids = [q["id"] for q in qs]
        eyebrow = f"Practice · {len(ids)} questions · does not count"
    cur = con.execute("INSERT INTO practice_attempts(learner_id, program, kind, items, started_at, deadline_at) "
                      "VALUES (?,?,?,?,?,?)", (lr["id"], P.slug, "timed" if mode == "timed" else "practice",
                                               json.dumps(ids), now(), deadline))
    con.commit()
    ctx = learner_ctx(con, lr, P, "practice")
    return render(request, "quiz.html", items=[P.bank[i] for i in ids], action=f"{P.base}/practice/{cur.lastrowid}",
                  intro=False, eyebrow=eyebrow, heading="Timed simulation" if deadline else "Practice set",
                  crumb="Practice", submit_label="Submit and see results", deadline=deadline, **ctx)


@app.post("/learn/{slug}/practice/{attempt_id}", response_class=HTMLResponse)
async def practice_submit(slug: str, attempt_id: int, request: Request):
    lr, P = need_enrolled(request, slug)
    con = db()
    att = con.execute("SELECT * FROM practice_attempts WHERE id=? AND learner_id=? AND program=? AND submitted_at IS NULL",
                      (attempt_id, lr["id"], P.slug)).fetchone()
    if not att:
        raise HTTPException(400, "This practice set was already submitted. Start a new one.")
    ans = await answers(request, json.loads(att["items"]))
    pct, right, items = grade(P, ans)
    con.execute("UPDATE practice_attempts SET score=?, submitted_at=? WHERE id=?", (pct, now(), attempt_id))
    record_responses(con, lr["id"], P.slug, att["kind"], attempt_id, items)
    con.commit()
    ctx = learner_ctx(con, lr, P, "practice")
    late = ""
    if att["deadline_at"] and datetime.now(timezone.utc) > datetime.fromisoformat(att["deadline_at"]) + timedelta(seconds=30):
        late = " You went over the time limit, so treat this score with care."
    ok = pct >= P.pass_mark
    return render(request, "result.html", pct=pct, right=right, total=len(items), ok=ok,
                  pass_label="At or above the pass mark",
                  headline="Practice result" if att["kind"] == "practice" else "Timed simulation result",
                  sub=("This did not count towards your certificate. Practice scores are a guide, not a prediction "
                       "of your final result." + late),
                  next_href=f"{P.base}/progress", next_label="See my weak areas and study plan",
                  back_href=f"{P.base}/practice", back_label="Another practice set", review_items=items,
                  crumb="Practice result", **ctx)


def linkedin_url(p: dict) -> str:
    d = date.fromisoformat(p["issued_on"])
    return "https://www.linkedin.com/profile/add?" + urlencode(dict(
        startTask="CERTIFICATION_NAME", name=f"Certificate of Completion: {p['course_title']}",
        organizationName=BRAND, issueYear=d.year, issueMonth=d.month,
        certUrl=f"{base_url()}/verify/{p['cert_id']}", certId=p["cert_id"]))


@app.get("/learn/{slug}/certificate", response_class=HTMLResponse)
def my_certificate(slug: str, request: Request):
    lr, P = need_enrolled(request, slug, allow_expired=True)
    con = db()
    ctx = learner_ctx(con, lr, P, "cert")
    row = con.execute("SELECT payload FROM certificates WHERE learner_id=? AND program=?", (lr["id"], P.slug)).fetchone()
    passed, fin = ctx["passed"], ctx["fin"]
    if not row:
        try:
            c = certs.issue(lr["name"], code=P.code, title=P.title, version=P.version,
                            issued_on=date.today().isoformat(), min_score=P.pass_mark, modules_required=P.n_modules,
                            extra_statement=P.cert_statement,
                            final_score=fin["score"] if fin else 0.0, modules_passed=len(passed),
                            identity_confirmed=bool(lr["first_login_at"]), seat_active=lr["company_id"] is not None)
        except certs.IneligibleError as ex:
            return render(request, "message.html", layout="app_base.html", heading="Not yet", badge="award",
                          eyebrow="Certificate", body=f"To get your certificate: {ex}.", cta_href=P.base,
                          cta_label="Back to my course", **ctx)
        payload = {k: getattr(c, k) for k in ("cert_id", "learner_name", "product", "course_title", "course_version",
                                              "issued_on", "statement")}
        con.execute("INSERT INTO certificates VALUES (?,?,?,?,?,?,NULL)",
                    (c.cert_id, lr["id"], P.slug, json.dumps(payload), c.signature, now()))
        audit(con, f"learner:{lr['id']}", "certificate_issued", c.cert_id)
        con.commit()
        row = {"payload": json.dumps(payload)}
        ctx = learner_ctx(con, lr, P, "cert")
    p = json.loads(row["payload"])
    url = f"{base_url()}/verify/{p['cert_id']}"
    return render(request, "certificate.html", p=p, qr=qr_svg(url), verify_url=url, linkedin_url=linkedin_url(p),
                  final_pct=round(fin["score"] * 100) if fin else "–", **ctx)


# ------------------------------------------------------------------ verification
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
                  verify_url=url, P=PROGRAMS.get(row["program"]))


@app.get("/healthz", include_in_schema=False)
def healthz():
    db().execute("SELECT 1")
    return {"ok": True, "programs": list(PROGRAMS)}


# ------------------------------------------------------------------ built-in third-party exam step
# Switched on per program in program.json, e.g. for PECB once a signed agreement exists:
#   "external_exam": {"enabled": true, "mode": "voucher" | "dashboard" | "link", "provider": "PECB",
#                     "name": "PECB ISO/IEC 42001 Lead Implementer exam", "url": "https://...", "steps": ["...", "..."]}
# voucher:   the owner loads exam codes; each learner who finishes the course gets one, once.
# dashboard: the learner asks for a seat; the owner registers them in the provider's partner dashboard.
# link:      the learner registers with the provider directly.
EXAM_STATUSES = {"requested": "Requested", "voucher_issued": "Voucher issued", "registered": "Registered",
                 "passed": "Passed", "not_passed": "Not passed yet"}


def exam_status(con, lid, slug):
    return con.execute("SELECT * FROM exam_status WHERE learner_id=? AND program=?", (lid, slug)).fetchone()


def set_exam_status(con, lid, slug, status, note=""):
    con.execute("INSERT INTO exam_status VALUES (?,?,?,?,?) ON CONFLICT(learner_id, program) "
                "DO UPDATE SET status=excluded.status, updated_at=excluded.updated_at, note=excluded.note",
                (lid, slug, status, now(), note))


def need_exam(request: Request, slug: str):
    lr, P = need_enrolled(request, slug, allow_expired=True)  # learners who finished keep their exam step
    if not P.exam_on:
        raise HTTPException(404, "This program has no exam step.")
    return lr, P


@app.get("/learn/{slug}/exam", response_class=HTMLResponse)
def exam_page(request: Request, slug: str):
    lr, P = need_exam(request, slug)
    con = db()
    ctx = learner_ctx(con, lr, P, "exam")
    voucher = con.execute("SELECT code, assigned_at FROM exam_vouchers WHERE learner_id=? AND program=?",
                          (lr["id"], P.slug)).fetchone()
    st = exam_status(con, lr["id"], P.slug)
    return render(request, "exam.html", X=P.external_exam, voucher=voucher, st=st,
                  st_label=EXAM_STATUSES.get(st["status"], "") if st else "", ready=bool(ctx["cert"] or ctx.get("fin")), **ctx)


@app.post("/learn/{slug}/exam")
def exam_request(request: Request, bg: BackgroundTasks, slug: str):
    lr, P = need_exam(request, slug)
    con = db()
    if not learner_status(con, lr["id"], P.slug)[1]:  # a passed final; the certificate itself is issued on first view
        raise HTTPException(400, "Finish the course and pass the final assessment first.")
    mode = P.external_exam["mode"]
    have = con.execute("SELECT 1 FROM exam_vouchers WHERE learner_id=? AND program=?", (lr["id"], P.slug)).fetchone()
    if mode == "voucher" and not have:
        cur = con.execute("UPDATE exam_vouchers SET learner_id=?, assigned_at=? WHERE id=(SELECT id FROM exam_vouchers "
                          "WHERE program=? AND learner_id IS NULL ORDER BY id LIMIT 1) AND learner_id IS NULL",
                          (lr["id"], now(), P.slug))
        if cur.rowcount:
            set_exam_status(con, lr["id"], P.slug, "voucher_issued")
            audit(con, f"learner:{lr['id']}", "exam_voucher_issued", P.slug)
        else:  # none left: queue the request and tell the owner
            set_exam_status(con, lr["id"], P.slug, "requested", "no voucher left")
    elif mode == "dashboard" and not exam_status(con, lr["id"], P.slug):
        set_exam_status(con, lr["id"], P.slug, "requested")
    else:
        return RedirectResponse(f"{P.base}/exam", status_code=303)
    con.commit()
    st = exam_status(con, lr["id"], P.slug)
    if st["status"] == "requested":
        bg.add_task(mailer.send, db, CONTACT, "exam_request", f"Exam request: {lr['name']} ({P.code})",
                    f"<p>{html.escape(lr['name'])} ({html.escape(lr['email'])}) finished {html.escape(P.title)} "
                    f"and is waiting for their {html.escape(P.external_exam.get('provider', ''))} exam. "
                    f"Open {base_url()}/owner/exams.</p>",
                    f"{lr['name']} ({lr['email']}) finished {P.title} and is waiting for their exam. "
                    f"Open {base_url()}/owner/exams.", f"exam:{lr['id']}:{P.slug}")
    return RedirectResponse(f"{P.base}/exam", status_code=303)


@app.get("/owner/exams", response_class=HTMLResponse)
def owner_exams(request: Request):
    need_owner(request)
    con = db()
    progs = []
    for P in PROGRAMS.values():
        if not P.external_exam:
            continue
        free = con.execute("SELECT COUNT(*) FROM exam_vouchers WHERE program=? AND learner_id IS NULL", (P.slug,)).fetchone()[0]
        rows = [dict(r) for r in con.execute(
            "SELECT s.*, l.name, l.email, c.name AS company FROM exam_status s JOIN learners l ON l.id=s.learner_id "
            "LEFT JOIN companies c ON c.id=l.company_id WHERE s.program=? ORDER BY s.status='requested' DESC, "
            "s.updated_at DESC", (P.slug,))]
        progs.append(dict(P=P, free=free, rows=rows))
    return render(request, "owner_exams.html", progs=progs, statuses=EXAM_STATUSES)


@app.post("/owner/exams/vouchers")
def owner_add_vouchers(request: Request, program: str = Form(...), codes: str = Form(...)):
    need_owner(request)
    P = prog(program)
    con = db()
    added = 0
    for code in {c.strip() for c in re.split(r"[\s,;]+", codes) if c.strip()}:
        try:
            con.execute("INSERT INTO exam_vouchers(program, code, added_at) VALUES (?,?,?)", (P.slug, code, now()))
            added += 1
        except sqlite3.IntegrityError:
            pass
    audit(con, "owner", "exam_vouchers_added", f"{P.slug} n={added}")
    con.commit()
    return RedirectResponse("/owner/exams", status_code=303)


@app.post("/owner/exams/status")
def owner_exam_status(request: Request, learner_id: int = Form(...), program: str = Form(...), status: str = Form(...)):
    need_owner(request)
    P = prog(program)
    if status not in EXAM_STATUSES:
        raise HTTPException(400, "Unknown status.")
    con = db()
    set_exam_status(con, learner_id, P.slug, status)
    audit(con, "owner", "exam_status", f"learner={learner_id} {P.slug} {status}")
    con.commit()
    return RedirectResponse("/owner/exams", status_code=303)


# ------------------------------------------------------------------ online checkout (Stripe) and waitlist
# Checkout is off until STRIPE_SECRET_KEY and STRIPE_WEBHOOK_SECRET are set AND a program sets
# checkout.seat_price_usd in its program.json. The company is created only when Stripe's signed webhook
# says the payment succeeded (never from the browser redirect), so access always follows payment.
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def checkout_on(P: programs.Program | None = None) -> bool:
    keys = bool(os.environ.get("STRIPE_SECRET_KEY")) and bool(os.environ.get("STRIPE_WEBHOOK_SECRET"))
    return keys and (P is None or (P.seat_price > 0 and P.status != "coming-soon"))


def waitlist_on(P: programs.Program) -> bool:
    return os.environ.get("WAITLIST_ON") == "1" and P.status != "live"


def stripe_api(path: str, data: dict) -> dict:
    """POST to the Stripe API (form-encoded). Tests replace this function."""
    auth = base64.b64encode(f"{os.environ['STRIPE_SECRET_KEY']}:".encode()).decode()
    req = urllib.request.Request(f"https://api.stripe.com/v1/{path}", data=urlencode(data).encode(), method="POST",
                                 headers={"Authorization": f"Basic {auth}",
                                          "Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())
    except (urllib.error.URLError, TimeoutError, ValueError):
        raise HTTPException(502, "The payment page could not be opened. Please try again or email us.")


def stripe_signature_ok(payload: bytes, header: str, secret: str, tolerance: int = 300) -> bool:
    """Check a Stripe-Signature header (t=<unix time>,v1=<hex HMAC-SHA256 of "t.payload">)."""
    parts = [p.split("=", 1) for p in header.split(",") if "=" in p]
    ts = next((v for k, v in parts if k == "t"), "")
    sigs = [v for k, v in parts if k == "v1"]
    if not ts.isdigit() or not sigs or abs(time.time() - int(ts)) > tolerance:
        return False
    want = hmac.new(secret.encode(), ts.encode() + b"." + payload, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(want, s) for s in sigs)


def buy_ctx(P, **kw):
    return dict(P=P, min_seats=P.min_seats, price=P.seat_price, tiers=P.tiers, max_seats=P.max_online_seats, **kw)


@app.get("/{slug}/buy", response_class=HTMLResponse)
def buy_page(request: Request, slug: str):
    P = prog(slug)
    if not checkout_on(P):
        raise HTTPException(404, "Online ordering isn't open for this program yet. Email us for team seats.")
    count_view(request, f"/{slug}/buy")
    return render(request, "buy.html", **buy_ctx(P, form={"src": link_src(request)}, error=""))


@app.post("/{slug}/buy", response_class=HTMLResponse)
def buy_start(request: Request, slug: str, company: str = Form(""), admin_email: str = Form(""),
              seats: int = Form(0), terms: str = Form(""), src: str = Form("")):
    P = prog(slug)
    if not checkout_on(P):
        raise HTTPException(404, "Online ordering isn't open for this program yet. Email us for team seats.")
    form = dict(company=company.strip(), admin_email=admin_email.strip().lower(), seats=seats,
                src=re.sub(r"[^a-z0-9.-]", "", src.lower())[:40])
    error = ("Enter your company name." if not form["company"] else
             "Enter a valid email address for the person who will manage seats." if not EMAIL_RE.match(form["admin_email"]) else
             f"The minimum online order is {P.min_seats} seats." if seats < P.min_seats else
             f"Online orders are limited to {P.max_online_seats} seats. Email us for a quote." if seats > P.max_online_seats else
             "Please accept the Terms of Service and Refund terms." if terms != "yes" else "")
    if error:
        return render(request, "buy.html", status_code=400, **buy_ctx(P, form=form, error=error))
    unit = P.price_for(seats)
    amount = seats * unit * 100
    con = db()
    oid = con.execute("INSERT INTO orders(program, seats, amount_cents, company, admin_email, status, created_at, src) "
                      "VALUES (?,?,?,?,?,?,?,?)", (P.slug, seats, amount, form["company"], form["admin_email"],
                                                   "pending", now(), form["src"] or None)).lastrowid
    con.commit()
    data = {"mode": "payment", "client_reference_id": str(oid), "customer_email": form["admin_email"],
            "success_url": f"{base_url()}/buy/done?order={oid}", "cancel_url": f"{base_url()}/{P.slug}/buy" + (f"?src={form['src']}" if form["src"] else ""),
            "line_items[0][quantity]": str(seats), "line_items[0][price_data][currency]": "usd",
            "line_items[0][price_data][unit_amount]": str(unit * 100),
            "line_items[0][price_data][product_data][name]": f"{P.title}: one learner seat ({P.access_period} access)",
            "metadata[order_id]": str(oid), "metadata[program]": P.slug,
            "invoice_creation[enabled]": "true", "billing_address_collection": "required",
            "custom_fields[0][key]": "company", "custom_fields[0][type]": "text",
            "custom_fields[0][label][type]": "custom", "custom_fields[0][label][custom]": "Company name (for the invoice)",
            "custom_fields[0][optional]": "true"}
    if os.environ.get("STRIPE_AUTOMATIC_TAX") == "1":
        data["automatic_tax[enabled]"] = "true"
    s = stripe_api("checkout/sessions", data)
    con.execute("UPDATE orders SET stripe_session=? WHERE id=?", (s["id"], oid))
    audit(con, "buyer", "order_started", f"order={oid} {P.slug} seats={seats}")
    con.commit()
    return RedirectResponse(s["url"], status_code=303)


@app.get("/buy/done", response_class=HTMLResponse)
def buy_done(request: Request, order: int = 0):
    o = db().execute("SELECT status FROM orders WHERE id=?", (order,)).fetchone()
    paid = bool(o) and o["status"] == "paid"
    return render(request, "message.html", badge="check" if paid else "clock", eyebrow="Order received",
                  heading="Thank you for your order" if paid else "We're confirming your payment",
                  body=("Your payment is confirmed. We've emailed a dashboard link to the person who will manage seats. "
                        "Enrol your learners from there." if paid else
                        "This usually takes under a minute. As soon as Stripe confirms the payment, we email a dashboard "
                        f"link to the person who will manage seats. Nothing arrived within an hour? Email {CONTACT}."),
                  cta_href="/", cta_label="Back to the home page")


@app.post("/stripe/webhook")
async def stripe_webhook(request: Request, bg: BackgroundTasks):
    secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
    payload = await request.body()
    if not secret or not stripe_signature_ok(payload, request.headers.get("stripe-signature", ""), secret):
        raise HTTPException(400, "Bad signature.")
    ev = json.loads(payload)
    obj = ev.get("data", {}).get("object", {})
    con = db()
    try:
        return _handle_stripe_event(con, bg, ev, obj)
    finally:  # a no-op UPDATE (a retried delivery) still opens a transaction: always end it
        con.commit()
        con.close()


def _handle_stripe_event(con, bg: BackgroundTasks, ev: dict, obj: dict):
    if ev.get("type") in ("checkout.session.completed", "checkout.session.async_payment_succeeded") \
            and obj.get("payment_status") == "paid":
        o = con.execute("SELECT * FROM orders WHERE stripe_session=?", (obj.get("id"),)).fetchone()
        if not o:
            return {"ok": True, "note": "unknown session"}
        # amount_subtotal is before tax; it must match what we priced.
        if int(obj.get("amount_subtotal", -1)) != o["amount_cents"]:
            audit(con, "stripe", "order_amount_mismatch", f"order={o['id']} got={obj.get('amount_subtotal')}")
            con.commit()
            return {"ok": True, "note": "amount mismatch, held for the owner"}
        # Only one webhook delivery may move the order from pending to paid (Stripe retries deliveries).
        if con.execute("UPDATE orders SET status='paid', paid_at=? WHERE id=? AND status='pending'",
                       (now(), o["id"])).rowcount:
            P = prog(o["program"])
            company = create_company(con, bg, o["company"], o["admin_email"], P, o["seats"], f"order:{o['id']}")
            con.execute("UPDATE orders SET company_id=? WHERE id=?", (company["id"], o["id"]))
            con.commit()
            bg.add_task(mailer.send, db, CONTACT, "order_paid", f"New order: {o['company']} · {o['seats']} × {P.code}",
                        f"<p>{html.escape(o['company'])} paid for {o['seats']} seats in {html.escape(P.title)} "
                        f"(${o['amount_cents'] / 100:,.2f} before tax).</p>",
                        f"{o['company']} paid for {o['seats']} seats in {P.title} (${o['amount_cents'] / 100:,.2f} before tax).",
                        f"order:{o['id']}")
    elif ev.get("type") == "checkout.session.expired":
        con.execute("UPDATE orders SET status='expired' WHERE stripe_session=? AND status='pending'", (obj.get("id"),))
        con.commit()
    return {"ok": True}


def waitlist_sig(email: str, slug: str) -> str:
    key = hmac.new(os.environ.get("CERT_SIGNING_KEY", "dev").encode(), b"ec-waitlist", hashlib.sha256).digest()
    return hmac.new(key, f"{slug}:{email}".encode(), hashlib.sha256).hexdigest()[:32]


def waitlist_leave_link(email: str, slug: str) -> str:
    return f"{base_url()}/waitlist/leave?" + urlencode(dict(p=slug, e=email, s=waitlist_sig(email, slug)))


@app.post("/{slug}/waitlist", response_class=HTMLResponse)
def waitlist_join(request: Request, slug: str, email: str = Form(""), company: str = Form(""),
                  seats: str = Form(""), consent: str = Form(""), website: str = Form("")):
    P = prog(slug)
    if not waitlist_on(P):
        raise HTTPException(404, "There is no waitlist for this program.")
    email = email.strip().lower()
    if website:  # honeypot: people never see this field, bots fill it in
        return render(request, "message.html", badge="check", heading="You're on the list", body="Thank you.")
    if not EMAIL_RE.match(email) or consent != "yes":
        raise HTTPException(400, "Enter a valid email address and tick the box so we may email you when it opens.")
    con = db()
    con.execute("INSERT INTO waitlist(program, email, company, seats, consent_at) VALUES (?,?,?,?,?) "
                "ON CONFLICT(program, email) DO UPDATE SET removed_at=NULL, consent_at=excluded.consent_at, "
                "company=excluded.company, seats=excluded.seats",
                (P.slug, email, company.strip()[:120], int(seats) if seats.strip().isdigit() else None, now()))
    con.commit()
    return render(request, "message.html", badge="check", eyebrow=P.title, heading="You're on the list",
                  body=f"We'll email {email} when {P.title} opens for enrolment, and only about that. "
                       "Every email has a one-click way to leave the list.",
                  cta_href=f"/{P.slug}", cta_label="Back to the program")


@app.get("/waitlist/leave", response_class=HTMLResponse)
def waitlist_leave(request: Request, p: str = "", e: str = "", s: str = ""):
    if not hmac.compare_digest(waitlist_sig(e, p), s):
        raise HTTPException(400, "This link isn't valid. Email us and we'll remove you by hand.")
    con = db()
    con.execute("UPDATE waitlist SET removed_at=? WHERE program=? AND email=? AND removed_at IS NULL", (now(), p, e))
    con.commit()
    return render(request, "message.html", badge="check", heading="You've left the list",
                  body="We won't email you about this program again.", cta_href="/", cta_label="Home")


@app.get("/owner/orders", response_class=HTMLResponse)
def owner_orders(request: Request):
    need_owner(request)
    con = db()
    orders = con.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 200").fetchall()
    wl = con.execute("SELECT program, COUNT(*) n, COALESCE(SUM(seats), 0) seats FROM waitlist "
                     "WHERE removed_at IS NULL GROUP BY program").fetchall()
    return render(request, "owner_orders.html", orders=orders, wl=wl, checkout=checkout_on(),
                  progs=list(PROGRAMS.values()))


templates.env.globals.update(checkout_on=checkout_on, waitlist_on=waitlist_on, tutor_on=tutor.enabled, BASE_URL=base_url())


@app.api_route("/owner/emails", methods=["GET", "POST"])
def owner_emails(request: Request, key: str = Form("")):
    """Plain-text log of the last 50 email attempts (sent / logged / failed, with the error)."""
    need_owner(request, key)
    rows = db().execute("SELECT at, to_email, kind, status, provider, error FROM outbox ORDER BY id DESC LIMIT 50")
    lines = [f"{r['at']}  {r['status']:<7} {r['provider'] or '':<8} {r['kind']:<12} {r['to_email']}"
             + (f"\n    error: {r['error']}" if r["error"] else "") for r in rows]
    return Response("\n".join(lines) or "No emails yet.", media_type="text/plain")


@app.api_route("/owner/visits", methods=["GET", "POST"])
def owner_visits(request: Request, key: str = Form("")):
    """Plain-text page-view counts for the last 30 days: by page, by source, and day by day."""
    need_owner(request, key)
    con = db()
    since = (datetime.now(timezone.utc) - timedelta(days=30)).date().isoformat()
    out = ["Visits, last 30 days (people only; bots skipped; no personal data kept)", "", "By page:"]
    out += [f"  {r['n']:>6}  {r['path']}" for r in con.execute(
        "SELECT path, SUM(n) n FROM page_views WHERE day >= ? GROUP BY path ORDER BY n DESC", (since,))]
    out += ["", "By source (src= link tag, or the referring site):"]
    out += [f"  {r['n']:>6}  {r['src']}" for r in con.execute(
        "SELECT src, SUM(n) n FROM page_views WHERE day >= ? GROUP BY src ORDER BY n DESC", (since,))]
    out += ["", "Day by day:"]
    out += [f"  {r['day']}  {r['n']:>5}" for r in con.execute(
        "SELECT day, SUM(n) n FROM page_views WHERE day >= ? GROUP BY day ORDER BY day DESC", (since,))]
    o = con.execute("SELECT COUNT(*) started, SUM(paid_at IS NOT NULL) paid FROM orders WHERE created_at >= ?",
                    (since,)).fetchone()
    out += ["", f"Checkouts started: {o['started']}   Paid: {o['paid'] or 0}", "", "Orders by source (started / paid):"]
    out += [f"  {r['started']:>3} / {r['paid'] or 0:<3} {r['src']}" for r in con.execute(
        "SELECT COALESCE(src, 'direct') src, COUNT(*) started, SUM(paid_at IS NOT NULL) paid FROM orders "
        "WHERE created_at >= ? GROUP BY COALESCE(src, 'direct') ORDER BY started DESC", (since,))]
    return Response("\n".join(out), media_type="text/plain")


@app.get("/owner/waitlist.csv")
def owner_waitlist_csv(request: Request):
    need_owner(request)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["program", "email", "company", "seats", "joined", "leave_link"])
    for r in db().execute("SELECT * FROM waitlist WHERE removed_at IS NULL ORDER BY program, id"):
        w.writerow([r["program"], r["email"], r["company"] or "", r["seats"] or "", r["consent_at"],
                    waitlist_leave_link(r["email"], r["program"])])
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=waitlist.csv"})


@app.get("/help", response_class=HTMLResponse)
def help_page(request: Request):
    return render(request, "help.html")


@app.get("/legal/{name}", response_class=HTMLResponse)
def legal_page(request: Request, name: str):
    if name not in LEGAL_PAGES:
        raise HTTPException(404)
    return render(request, f"legal/{name}.html")


# ------------------------------------------------------------------ printable study guide (from the lessons themselves)
def study_guide(P: programs.Program) -> list[dict]:
    out = []
    for m in P.modules:
        h = m["html"]
        obj = re.search(r'<div class="box objectives"[^>]*>.*?<ul>(.*?)</ul>', h, re.S)
        keys = [re.sub(r"^\s*<h3>[^<]*</h3>", "", k).strip()
                for k in re.findall(r'<div class="box key"[^>]*>(.*?)</div>', h, re.S)]
        out.append(dict(n=m["n"], title=m["title"], minutes=m["minutes"], objectives=obj.group(1) if obj else "",
                        key_ideas=keys, sections=[t for _, t in m["toc"]], cites=m["cites"][:8],
                        terms=[t for t in P.glossary if t["module"] == m["n"]]))
    return out


@app.get("/learn/{slug}/study-guide", response_class=HTMLResponse)
def study_guide_page(request: Request, slug: str):
    lr, P = need_enrolled(request, slug)
    return render(request, "study_guide.html", guide=study_guide(P), learner=lr,
                  **{k: v for k, v in learner_ctx(db(), lr, P, "guide").items() if k != "learner"})


# ------------------------------------------------------------------ course tutor (off unless TUTOR_ON=1)
# Questions and answers are kept in tutor_log so a person can review a sample every week (15_ §4).
TUTOR_CLIENT = None  # tests inject a fake client here


@app.get("/learn/{slug}/ask", response_class=HTMLResponse)
def tutor_page(request: Request, slug: str):
    lr, P = need_enrolled(request, slug)
    if not tutor.enabled():
        raise HTTPException(404, "The course tutor isn't switched on yet.")
    return render(request, "tutor.html", q="", A=None, **learner_ctx(db(), lr, P, "ask"))


@app.post("/learn/{slug}/ask", response_class=HTMLResponse)
def tutor_ask(request: Request, slug: str, question: str = Form("")):
    lr, P = need_enrolled(request, slug)
    if not tutor.enabled():
        raise HTTPException(404, "The course tutor isn't switched on yet.")
    con = db()
    ctx = learner_ctx(con, lr, P, "ask")
    used = con.execute("SELECT COUNT(*) FROM tutor_log WHERE learner_id=? AND at>=?",
                       (lr["id"], (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(timespec="seconds"))).fetchone()[0]
    question = question.strip()[:tutor.MAX_QUESTION]
    if not question:
        return render(request, "tutor.html", q="", A=None, **ctx)
    if used >= tutor.DAILY_LIMIT:
        A = dict(status="limit", parts=[], covered=False, modules=[], excerpts=[])
    else:
        A = tutor.ask(P, question, client=TUTOR_CLIENT)
    con.execute("INSERT INTO tutor_log(learner_id, program, at, question, status, excerpts, answer) VALUES (?,?,?,?,?,?,?)",
                (lr["id"], P.slug, now(), question, A["status"], json.dumps(A["excerpts"]), json.dumps(A["parts"])))
    con.commit()
    return render(request, "tutor.html", q=question, A=A, **ctx)


# ------------------------------------------------------------------ free diagnostic (public, nothing stored)
# A short check across every module, from items reserved for it (never used in quizzes or the final).
# Nothing about the visitor is stored: grading is stateless, and there is no email gate.
def diagnostic_program(slug):
    P = prog(slug)
    if not P.diagnostic:
        raise HTTPException(404, "This program has no diagnostic.")
    return P


@app.get("/{slug}/diagnostic", response_class=HTMLResponse)
def diagnostic_page(request: Request, slug: str):
    P = diagnostic_program(slug)
    ids = random.sample(P.diagnostic, len(P.diagnostic))
    return render(request, "diagnostic.html", P=P, items=[P.bank[i] for i in ids], ids=",".join(ids))


@app.post("/{slug}/diagnostic", response_class=HTMLResponse)
async def diagnostic_submit(request: Request, slug: str):
    P = diagnostic_program(slug)
    form = await request.form()
    ids = [i for i in str(form.get("ids", "")).split(",") if i in P.diagnostic] or P.diagnostic
    pct, right, items = grade(P, {i: sorted(form.getlist(i)) for i in ids})
    by_mod = {}
    for r in items:
        m = by_mod.setdefault(module_of(r["q"]), dict(right=0, seen=0))
        m["seen"] += 1
        m["right"] += r["ok"]
    rows = [dict(n=n, title=P.mod[n]["title"], minutes=P.mod[n]["minutes"], **v) for n, v in sorted(by_mod.items())]
    return render(request, "diagnostic.html", P=P, result=True, pct=round(pct * 100), right=right, total=len(items),
                  rows=rows, gaps=[r for r in rows if r["right"] < r["seen"]], review_items=items)


# ------------------------------------------------------------------ glossary (public for search, and inside the course)
def glossary_ctx(P):
    if not P.glossary:
        raise HTTPException(404, "This program has no glossary yet.")
    letters = sorted({t["term"][0].upper() for t in P.glossary})
    lib = P.content_dir / "data" / "reference_library.json"
    refs = {r["ref_id"]: r for r in json.loads(lib.read_text())} if lib.exists() else {}
    return dict(P=P, terms=P.glossary, letters=letters, refs=refs)


@app.get("/{slug}/glossary", response_class=HTMLResponse)
def glossary_public(request: Request, slug: str):
    return render(request, "glossary.html", layout="site_base.html", **glossary_ctx(prog(slug)))


@app.get("/learn/{slug}/glossary", response_class=HTMLResponse)
def glossary_learner(request: Request, slug: str):
    lr, P = need_enrolled(request, slug)
    return render(request, "glossary.html", layout="app_base.html", **glossary_ctx(P),
                  **{k: v for k, v in learner_ctx(db(), lr, P, "glossary").items() if k != "P"})


# Registered last so it never shadows the routes above.
@app.get("/{slug}", response_class=HTMLResponse)
def program_page(request: Request, slug: str):
    P = prog(slug)
    count_view(request, f"/{slug}")
    return render(request, program_template(P), src_q=link_src(request), **program_page_ctx(P))
