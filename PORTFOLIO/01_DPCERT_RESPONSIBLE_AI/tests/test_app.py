"""End-to-end test of the learning platform: owner -> company -> learner -> certificate -> verify."""
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["OWNER_KEY"] = "owner-test"
os.environ["CERT_SIGNING_KEY"] = "test-only-key"
os.environ["DB_PATH"] = tempfile.mktemp(suffix=".db")

from fastapi.testclient import TestClient  # noqa: E402
from app import main  # noqa: E402


def correct_form(html, bank):
    return {qid: list(bank[qid]["correct"]) for qid in dict.fromkeys(re.findall(r'name="(GAA-P1-\d{3})"', html))}


class Platform(unittest.TestCase):
    def test_full_journey(self):
        c = TestClient(main.app)
        r = c.post("/owner/companies", data={"key": "wrong", "name": "X", "admin_email": "a@x.com", "seats": 1})
        self.assertEqual(r.status_code, 403)
        r = c.post("/owner/companies", data={"key": "owner-test", "name": "Example Corp", "admin_email": "a@example.com", "seats": 1})
        admin_link = re.search(r"/login/[\w-]+", r.text).group(0)

        admin = TestClient(main.app)
        admin.get(admin_link)
        admin.post("/admin/learners", data={"name": "Ada Example", "email": "ada@example.com"})
        r = admin.post("/admin/learners", data={"name": "Bob", "email": "bob@example.com"})
        self.assertEqual(r.status_code, 400)  # seat limit
        page = admin.get("/admin").text
        learner_link = re.search(r"/login/[\w-]+", page.split("Ada Example")[1]).group(0)

        lr = TestClient(main.app)
        self.assertEqual(lr.get("/learn").status_code, 401)
        lr.get(learner_link)
        self.assertIn("Pass all 8 modules first", lr.get("/learn/final").text)
        for n in range(1, 9):
            self.assertIn("Module %d quiz" % n, lr.get(f"/learn/module/{n}").text)
            html = lr.get(f"/learn/module/{n}/quiz").text
            self.assertNotIn('"correct"', html)  # answers never sent to the browser
            self.assertLessEqual(len(set(re.findall(r'name="(GAA-P1-\d{3})"', html))), main.MODULE_QUIZ_ITEMS)
            action = re.search(r'action="(/learn/module/\d/quiz/\d+)"', html).group(1)
            r = lr.post(action, data=correct_form(html, main.BANK))
            self.assertEqual(lr.post(action, data={}).status_code, 400)  # no resubmission
            self.assertIn("Module passed", r.text)
        html = lr.get("/learn/final").text
        attempt = re.search(r'/learn/final/(\d+)', html).group(0)
        r = lr.post(attempt, data=correct_form(html, main.BANK))
        self.assertIn("Passed", r.text)
        self.assertEqual(lr.post(attempt, data={}).status_code, 400)  # no resubmission
        cert_page = lr.get("/learn/certificate").text
        cert_id = re.search(r"GAA-P1-\d{4}-[A-Z0-9]{6}", cert_page).group(0)
        self.assertIn("Ada Example", cert_page)
        self.assertIn("Valid", TestClient(main.app).get(f"/verify/{cert_id}").text)
        self.assertIn("No certificate found", TestClient(main.app).get("/verify/GAA-P1-2026-NOPE00").text)
        report = admin.get("/admin/report.csv").text
        self.assertIn(cert_id, report)
        self.assertIn("<svg", cert_page)  # QR code rendered
        self.assertIn("Certified", admin.get("/admin").text)

    def test_bulk_add_and_pages(self):
        c = TestClient(main.app)
        for path in ("/", "/verify", "/signin", "/owner", "/static/app.css", "/static/app.js", "/healthz"):
            self.assertEqual(c.get(path).status_code, 200, path)
        self.assertEqual(c.get("/nope").status_code, 404)
        r = c.post("/owner/companies", data={"key": "owner-test", "name": "Z", "admin_email": "z@z.com", "seats": 3})
        self.assertIn("Customers", c.get("/owner").text)  # owner session cookie set
        admin = TestClient(main.app); admin.get(re.search(r"/login/[\w-]+", r.text).group(0))
        r = admin.post("/admin/learners/bulk", data={"lines": "Ann One, ann@z.com\nBad line\nBen Two <ben@z.com>\n"
                                                              "Ann Dup, ann@z.com\nCal Three, cal@z.com\nDee Four, dee@z.com"})
        self.assertIn("Added 3 learners", r.text)
        self.assertIn("Skipped 3", r.text)
        self.assertIn("Ben Two", r.text)

    def test_wrong_answers_fail(self):
        c = TestClient(main.app)
        r = c.post("/owner/companies", data={"key": "owner-test", "name": "Y", "admin_email": "y@y.com", "seats": 2})
        admin = TestClient(main.app); admin.get(re.search(r"/login/[\w-]+", r.text).group(0))
        admin.post("/admin/learners", data={"name": "Cy", "email": "cy@y.com"})
        link = re.search(r"/login/[\w-]+", admin.get("/admin").text.split("Cy")[1]).group(0)
        lr = TestClient(main.app); lr.get(link)
        action = re.search(r'action="(/learn/module/1/quiz/\d+)"', lr.get("/learn/module/1/quiz").text).group(1)
        r = lr.post(action, data={})
        self.assertIn("Not passed yet", r.text)
        self.assertIn("Not yet", lr.get("/learn/certificate").text)

    def test_email_signin_and_invites(self):
        c = TestClient(main.app)
        r = c.post("/owner/companies", data={"key": "owner-test", "name": "Mail Co", "admin_email": "boss@mail.co", "seats": 3})
        admin = TestClient(main.app); admin.get(re.search(r"/login/[\w-]+", r.text).group(0))
        admin.post("/admin/learners", data={"name": "Eve Mail", "email": "eve@mail.co"})
        con = main.db()
        self.assertEqual(con.execute("SELECT COUNT(*) FROM outbox WHERE to_email='eve@mail.co' AND kind='invite'").fetchone()[0], 1)
        self.assertEqual(con.execute("SELECT COUNT(*) FROM outbox WHERE to_email='boss@mail.co' AND kind='admin_invite'").fetchone()[0], 1)
        lid = con.execute("SELECT id FROM learners WHERE email='eve@mail.co'").fetchone()[0]
        admin.post(f"/admin/learners/{lid}/invite")
        self.assertEqual(con.execute("SELECT COUNT(*) FROM outbox WHERE to_email='eve@mail.co' AND kind='invite'").fetchone()[0], 2)
        # sign-in page: same answer for unknown emails, one-time link for known ones
        u = TestClient(main.app)
        self.assertIn("Check your email", u.post("/signin", data={"email": "nobody@nowhere.co"}).text)
        self.assertIn("Check your email", u.post("/signin", data={"email": "EVE@mail.co"}).text)
        tok = con.execute("SELECT token FROM login_links WHERE email='eve@mail.co' ORDER BY created_at DESC").fetchone()[0]
        self.assertEqual(con.execute("SELECT COUNT(*) FROM outbox WHERE to_email='nobody@nowhere.co'").fetchone()[0], 0)
        r = u.get(f"/signin/{tok}")
        self.assertIn("Eve Mail", r.text)  # landed on the learner dashboard
        self.assertEqual(TestClient(main.app).get(f"/signin/{tok}").status_code, 400)  # one-time
        for _ in range(4):
            u.post("/signin", data={"email": "eve@mail.co"})
        self.assertEqual(con.execute("SELECT COUNT(*) FROM outbox WHERE to_email='eve@mail.co' AND kind='signin'").fetchone()[0], 3)

    def test_mailer_provider(self):
        from unittest import mock
        from app import mailer
        with mock.patch.dict(os.environ, {"EMAIL_PROVIDER": "resend", "EMAIL_API_KEY": "k", "EMAIL_FROM": "A <a@x.co>"}), \
                mock.patch.object(mailer, "_post", return_value={"id": "abc"}) as post:
            self.assertEqual(mailer.send(main.db, "t@x.co", "test", "S", "<p>h</p>", "h"), "sent")
            self.assertEqual(post.call_args[0][0], "https://api.resend.com/emails")
        self.assertEqual(mailer.send(main.db, "t@x.co", "test", "S", "<p>h</p>", "h"), "logged")


if __name__ == "__main__":
    unittest.main()
