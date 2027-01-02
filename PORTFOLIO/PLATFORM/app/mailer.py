"""Transactional email: invites and sign-in links.

Providers (env EMAIL_PROVIDER):
    log       default. Nothing is sent; the message is recorded in the outbox table only.
    resend    https://resend.com  (EMAIL_API_KEY = Resend API key)
    postmark  https://postmarkapp.com  (EMAIL_API_KEY = Postmark server token)
    smtp      any SMTP server, e.g. Gmail: SMTP_HOST=smtp.gmail.com, SMTP_PORT=587, SMTP_USER=<gmail address>,
              SMTP_PASSWORD=<Google app password>. Gmail allows about 500 messages a day and only sends
              "from" the account itself or a verified "Send mail as" alias.

EMAIL_FROM must be an address on a domain verified with the provider,
e.g. "Equality Consultation <learn@send.yourdomain.com>" (see PORTFOLIO/DOMAIN_AND_EMAIL_SETUP.md).
Every attempt is written to the `outbox` table (status sent / logged / failed).
"""
from __future__ import annotations

import json
import os
import smtplib
from email.message import EmailMessage
import urllib.error
import urllib.request
from datetime import datetime, timezone

OUTBOX_SCHEMA = """
CREATE TABLE IF NOT EXISTS outbox(id INTEGER PRIMARY KEY, at TEXT NOT NULL, to_email TEXT NOT NULL, kind TEXT NOT NULL,
  subject TEXT NOT NULL, ref TEXT, status TEXT NOT NULL, provider TEXT, provider_id TEXT, error TEXT);
CREATE INDEX IF NOT EXISTS outbox_to ON outbox(to_email, kind, at);
"""


def provider() -> str:
    return os.environ.get("EMAIL_PROVIDER", "log").strip().lower() or "log"


def enabled() -> bool:
    if not os.environ.get("EMAIL_FROM"):
        return False
    if provider() == "smtp":
        return bool(os.environ.get("SMTP_USER")) and bool(os.environ.get("SMTP_PASSWORD"))
    return provider() in {"resend", "postmark"} and bool(os.environ.get("EMAIL_API_KEY"))


def _post(url: str, headers: dict, body: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Accept": "application/json",
                                          "User-Agent": "EqualityConsultation-Platform/1.0", **headers})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read() or b"{}")


def _send_resend(to, subject, html, text):
    r = _post("https://api.resend.com/emails", {"Authorization": f"Bearer {os.environ['EMAIL_API_KEY']}"},
              {"from": os.environ["EMAIL_FROM"], "to": [to], "subject": subject, "html": html, "text": text,
               "reply_to": os.environ.get("EMAIL_REPLY_TO") or None})
    return r.get("id", "")


def _send_postmark(to, subject, html, text):
    r = _post("https://api.postmarkapp.com/email", {"X-Postmark-Server-Token": os.environ["EMAIL_API_KEY"]},
              {"From": os.environ["EMAIL_FROM"], "To": to, "Subject": subject, "HtmlBody": html, "TextBody": text,
               "ReplyTo": os.environ.get("EMAIL_REPLY_TO") or None, "MessageStream": "outbound"})
    return str(r.get("MessageID", ""))


def _send_smtp(to, subject, html, text):
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = os.environ["EMAIL_FROM"], to, subject
    if os.environ.get("EMAIL_REPLY_TO"):
        msg["Reply-To"] = os.environ["EMAIL_REPLY_TO"]
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")
    host, port = os.environ.get("SMTP_HOST", "smtp.gmail.com"), int(os.environ.get("SMTP_PORT", "587"))
    if port == 465:
        conn = smtplib.SMTP_SSL(host, port, timeout=15)
    else:
        conn = smtplib.SMTP(host, port, timeout=15)
        conn.starttls()
    with conn:
        conn.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        conn.send_message(msg)
    return msg.get("Message-ID", "") or ""


SENDERS = {"resend": _send_resend, "postmark": _send_postmark, "smtp": _send_smtp}


def send(db_factory, to: str, kind: str, subject: str, html: str, text: str, ref: str = "") -> str:
    """Send one email and record it. Returns the status. Never raises (runs in background tasks)."""
    status, pid, err, prov = "logged", "", "", provider()
    if enabled():
        try:
            pid = SENDERS[prov](to, subject, html, text)
            status = "sent"
        except urllib.error.HTTPError as e:
            status, err = "failed", f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
        except Exception as e:  # network errors, bad config
            status, err = "failed", repr(e)[:300]
    con = db_factory()
    con.execute("INSERT INTO outbox(at, to_email, kind, subject, ref, status, provider, provider_id, error) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(timespec="seconds"), to, kind, subject, ref, status, prov, pid,
                 err))
    con.commit()
    con.close()
    return status
