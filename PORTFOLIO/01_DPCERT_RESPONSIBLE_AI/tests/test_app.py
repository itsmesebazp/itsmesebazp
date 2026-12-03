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
            html = lr.get(f"/learn/module/{n}").text
            self.assertNotIn('"correct"', html)  # answers never sent to the browser
            r = lr.post(f"/learn/module/{n}", data=correct_form(html, main.BANK))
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

    def test_wrong_answers_fail(self):
        c = TestClient(main.app)
        r = c.post("/owner/companies", data={"key": "owner-test", "name": "Y", "admin_email": "y@y.com", "seats": 2})
        admin = TestClient(main.app); admin.get(re.search(r"/login/[\w-]+", r.text).group(0))
        admin.post("/admin/learners", data={"name": "Cy", "email": "cy@y.com"})
        link = re.search(r"/login/[\w-]+", admin.get("/admin").text.split("Cy")[1]).group(0)
        lr = TestClient(main.app); lr.get(link)
        r = lr.post("/learn/module/1", data={})
        self.assertIn("Not passed yet", r.text)
        self.assertIn("Not yet", lr.get("/learn/certificate").text)


if __name__ == "__main__":
    unittest.main()
