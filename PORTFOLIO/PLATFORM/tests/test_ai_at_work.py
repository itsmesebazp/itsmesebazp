"""Checks on the AI at Work course (slug ai-at-work): content shape, the main-site contract keys,
claims wording, sources, and that it stays unpurchasable while its status is coming-soon."""
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OWNER_KEY", "owner-test")
os.environ.setdefault("CERT_SIGNING_KEY", "test-only-key")
os.environ.setdefault("DB_PATH", tempfile.mktemp(suffix=".db"))
os.environ.setdefault("PROGRAMS_FILE", str(ROOT / "tests" / "fixtures" / "programs.json"))

from fastapi.testclient import TestClient  # noqa: E402
from app import main  # noqa: E402
from app.programs import load_program  # noqa: E402

DIR = (ROOT / ".." / "01_DPCERT_RESPONSIBLE_AI" / "ai_at_work").resolve()
META = json.loads((DIR / "course" / "program.json").read_text())
P = load_program(DIR)
REGISTER = (DIR.parent / "21_SOURCE_REGISTER.md").read_text()
BANNED = re.compile(r"\b(certified|accredited|accreditation|certification|approved by)\b", re.I)


class Content(unittest.TestCase):
    def test_registered(self):
        reg = json.loads((ROOT / "programs.json").read_text())
        self.assertIn("../01_DPCERT_RESPONSIBLE_AI/ai_at_work", [e["content"] for e in reg["programs"]])

    def test_main_site_contract_keys(self):
        for k in ("slug", "title", "summary", "audience", "frameworks", "modules", "checkout", "access_period",
                  "pass_mark"):
            self.assertIn(k, META)
        self.assertEqual(META["slug"], "ai-at-work")
        self.assertEqual(META["pass_mark"], 0.75)
        self.assertEqual(META["access_period"], "12 months")
        self.assertEqual(len(META["modules"]), 4)
        self.assertTrue(all(m["title"] for m in META["modules"]))
        self.assertEqual(len(list(P.worksheets.glob("*.csv"))), 2)

    def test_live(self):
        self.assertEqual(P.status, "live")  # owner approved going live 2026-12-20
        self.assertNotIn("draft", P.version.lower())
        for k in ("headline", "lede", "who", "why_now", "outcomes", "modules", "faq", "sources"):
            self.assertIn(k, P.page)
        self.assertEqual(set(P.page["modules"]), {"1", "2", "3", "4"})

    def test_candidate_price_same_as_level1(self):
        self.assertEqual(P.tiers, [(1, 49), (10, 39), (50, 29)])
        self.assertEqual([P.price_for(n) for n in (1, 9, 10, 49, 50, 499)], [49, 49, 39, 39, 29, 29])

    def test_no_credential_claims(self):
        text = json.dumps({k: META[k] for k in ("title", "summary", "tagline", "audience", "frameworks", "cert_line",
                                                "modules", "page")})
        for m in P.modules:
            text += m["html"]
        self.assertIsNone(BANNED.search(text), BANNED.search(text) and BANNED.search(text).group(0))
        self.assertNotIn("equalityconsultation.com", text)

    def test_modules_and_bank(self):
        self.assertEqual(P.module_quiz_items, 8)
        self.assertEqual(P.final_items, 20)
        self.assertEqual(len(P.bank), 64)
        for m in P.modules:
            items = P.module_items(m["n"])
            self.assertEqual(len(items), 16)
            self.assertEqual(len({q["objective"] for q in items}), 4)
            self.assertIn('class="box exercise"', m["html"])
            self.assertIn('class="box scenario"', m["html"])
            for href in re.findall(r'href="/files/ai-at-work/([^"]+)"', m["html"]):
                self.assertTrue((P.worksheets / href).exists(), href)
        for q in P.bank.values():
            self.assertEqual(set(q["options"]), set("ABCD"))
            self.assertEqual(len(q["correct"]), 1)
            self.assertEqual(set(q["distractor_explanations"]) | set(q["correct"]), set("ABCD"))
        letters = [q["correct"][0] for q in P.bank.values()]
        self.assertLessEqual(max(map(letters.count, "ABCD")) - min(map(letters.count, "ABCD")), 2)
        self.assertEqual(len(P.draw_final()), 20)
        self.assertEqual(len(P.draw_module_quiz(1)), 8)

    def test_sources_in_register(self):
        for q in P.bank.values():
            for sid in re.findall(r"S\d+", q["source"]["source_register"]):
                self.assertIn(f"| {sid} |", REGISTER, q["id"])
            if q["verification_status"].startswith("VERIFIED"):
                self.assertTrue(q["source"]["source_register"], q["id"])
        cites = {c for m in P.modules for c in m["cites"]}
        self.assertTrue({"NIST AI 600-1", "Mata v. Avianca", "EU AI Act Art. 4, as amended"} <= cites, cites)
        self.assertIn("not legal advice", P.modules[3]["html"])

    def test_length(self):
        self.assertTrue(1.5 <= float(P.total_hours) <= 3, P.total_hours)


class App(unittest.TestCase):
    def setUp(self):
        self._saved = dict(main.PROGRAMS)
        main.PROGRAMS["ai-at-work"] = P
        os.environ.update(STRIPE_SECRET_KEY="sk_test_x", STRIPE_WEBHOOK_SECRET="whsec_test")

    def tearDown(self):
        main.PROGRAMS.clear()
        main.PROGRAMS.update(self._saved)
        for k in ("STRIPE_SECRET_KEY", "STRIPE_WEBHOOK_SECRET"):
            os.environ.pop(k, None)

    def test_page_and_checkout_open(self):
        c = TestClient(main.app)
        page = c.get("/ai-at-work")
        self.assertEqual(page.status_code, 200)
        self.assertIn("AI at Work", page.text)
        self.assertIn("/ai-at-work/buy", page.text)
        self.assertTrue(main.checkout_on(P))
        buy = c.get("/ai-at-work/buy")
        self.assertEqual(buy.status_code, 200)
        self.assertIn("$49 per seat, $39 from 10 seats, $29 from 50 seats", buy.text)

    def test_learner_can_finish_and_get_certificate(self):
        r = TestClient(main.app).post("/owner/companies", data={"key": os.environ["OWNER_KEY"], "name": "AAW Co",
                                                                 "admin_email": "boss@aaw.example", "seats": 2,
                                                                 "program": "ai-at-work"})
        admin = TestClient(main.app)
        admin.get(re.search(r"/login/[\w-]+", r.text).group(0))
        admin.post("/admin/learners", data={"program": "ai-at-work", "name": "Ana Aaw", "email": "ana@aaw.example"})
        tok = main.db().execute("SELECT token FROM learners WHERE name='Ana Aaw'").fetchone()[0]
        lr = TestClient(main.app)
        lr.get(f"/login/{tok}")
        lesson = lr.get(f"{P.base}/module/2")
        self.assertEqual(lesson.status_code, 200)
        self.assertIn("Keeping data safe", lesson.text)
        self.assertIn('href="/files/ai-at-work/ai-use-check.csv"', lesson.text)  # served once in the registry
        qid = re.compile(r'name="([A-Z]+-[A-Z0-9]+-\d+)"')

        def answers(html):
            return {q: list(P.bank[q]["correct"]) for q in dict.fromkeys(qid.findall(html))}
        for m in P.modules:
            html = lr.get(f"{P.base}/module/{m['n']}/quiz").text
            self.assertEqual(len(set(qid.findall(html))), 8)
            lr.post(re.search(rf'action="({P.base}/module/{m["n"]}/quiz/\d+)"', html).group(1), data=answers(html))
        html = lr.get(f"{P.base}/final").text
        lr.post(re.search(rf"{P.base}/final/\d+", html).group(0), data=answers(html))
        cert = lr.get(f"{P.base}/certificate")
        self.assertEqual(cert.status_code, 200)
        self.assertIn("Certificate of Completion", cert.text)
        self.assertIn("AI at Work", cert.text)


if __name__ == "__main__":
    unittest.main()
