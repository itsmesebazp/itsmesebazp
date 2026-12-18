"""The SMTP (e.g. Gmail) email option builds a proper message and logs it as sent."""
import os
import sqlite3
import unittest
from unittest import mock

from app import mailer


class FakeSMTP:
    sent = []

    def __init__(self, host, port, timeout=None):
        self.host, self.port = host, port

    def starttls(self):
        self.tls = True

    def login(self, user, pw):
        self.user = user

    def send_message(self, msg):
        FakeSMTP.sent.append((self.host, self.port, self.user, msg))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class SMTPTests(unittest.TestCase):
    def db(self):
        con = sqlite3.connect(self.path)
        con.executescript(mailer.OUTBOX_SCHEMA)
        return con

    def setUp(self):
        import tempfile
        self.path = tempfile.mktemp(suffix=".db")
        FakeSMTP.sent.clear()

    def test_off_without_password(self):
        with mock.patch.dict(os.environ, {"EMAIL_PROVIDER": "smtp", "EMAIL_FROM": "a@b.c", "SMTP_USER": "a@b.c"}, clear=False):
            os.environ.pop("SMTP_PASSWORD", None)
            self.assertFalse(mailer.enabled())

    def test_sends_via_smtp(self):
        env = {"EMAIL_PROVIDER": "smtp", "EMAIL_FROM": "Team <a@b.c>", "SMTP_USER": "a@b.c", "SMTP_PASSWORD": "x",
               "EMAIL_REPLY_TO": "help@b.c"}
        with mock.patch.dict(os.environ, env), mock.patch.object(mailer.smtplib, "SMTP", FakeSMTP):
            status = mailer.send(self.db, "learner@x.y", "invite", "Hello", "<p>Hi</p>", "Hi", "ref1")
        self.assertEqual(status, "sent")
        host, port, user, msg = FakeSMTP.sent[0]
        self.assertEqual((host, port, user), ("smtp.gmail.com", 587, "a@b.c"))
        self.assertEqual(msg["To"], "learner@x.y")
        self.assertEqual(msg["Reply-To"], "help@b.c")
        self.assertTrue(msg.is_multipart())
        row = self.db().execute("SELECT status, provider FROM outbox").fetchone()
        self.assertEqual(row, ("sent", "smtp"))


class OwnerEmailLog(unittest.TestCase):
    def test_owner_only(self):
        os.environ.setdefault("DB_PATH", __import__("tempfile").mktemp(suffix=".db"))
        os.environ["OWNER_KEY"] = os.environ.get("OWNER_KEY") or "test-owner-key"
        from fastapi.testclient import TestClient
        from app import main
        c = TestClient(main.app)
        self.assertEqual(c.get("/owner/emails").status_code, 403)
        r = c.post("/owner/emails", data={"key": os.environ["OWNER_KEY"]})
        self.assertEqual(r.status_code, 200)
        self.assertIn("text/plain", r.headers["content-type"])


if __name__ == "__main__":
    unittest.main()
