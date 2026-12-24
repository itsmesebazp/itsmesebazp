"""Run: python3 -m unittest discover -s tests   (from the opportunity folder)"""
import os
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import financial_model as fm  # noqa: E402
import lead_scoring as ls  # noqa: E402
import qbank  # noqa: E402



class QuestionBank(unittest.TestCase):
    def test_bank_valid(self):
        self.assertEqual(qbank.validate(qbank.load()), [])

    def test_no_item_served_unapproved_when_approved_only(self):
        self.assertEqual(qbank.practice_test(qbank.load(), 10, seed=1, approved_only=True), [])

    def test_practice_hides_answers_and_progresses(self):
        t = qbank.practice_test(qbank.load(), 8, seed=3)
        self.assertEqual(len(t), 8)
        self.assertTrue(all("correct" not in i and "explanation" not in i for i in t))

    def test_scoring_identifies_weakness(self):
        items = qbank.load()
        answers = {i["id"]: i["correct"] for i in items}
        for bad in (i for i in items if i["objective"] == "LO3.2"):
            answers[bad["id"]] = [k for k in bad["options"] if k not in bad["correct"]][:1]
        r = qbank.score(items, answers)
        self.assertIn("LO3.2", r["weak_objectives"])
        self.assertIn("do not predict or guarantee", r["disclaimer"])


class LeadScoring(unittest.TestCase):
    def setUp(self):
        self.con = sqlite3.connect(":memory:")
        self.con.executescript(ls.SCHEMA.read_text())
        self.con.execute("INSERT INTO accounts(account_id, company_name, industry, employee_band, source_url, "
                         "discovered_at, discovered_by) VALUES (1,'X','hr_tech','500-1999','https://x.example','2026-11-01','manual')")

    def test_fit_without_need_is_not_hot(self):
        for s in ["eu_market_presence", "existing_privacy_program", "recent_funding_or_expansion", "ai_product_launch",
                  "colorado_or_nyc_exposure"]:
            self.con.execute("INSERT INTO evidence(account_id, signal, detail, source_url, observed_at) "
                             "VALUES (1,?,'d','https://x.example/e','2026-11-01')", (s,))
        pts, tier, _ = ls.score_account(self.con, 1, "2026-12-02")
        self.assertGreaterEqual(pts, ls.HOT)
        self.assertEqual(tier, "WARM")

    def test_stale_evidence_ignored(self):
        self.con.execute("INSERT INTO evidence(account_id, signal, detail, source_url, observed_at) "
                         "VALUES (1,'inbound_interest','d','https://x.example/e','2025-01-01')")
        _, _, reasons = ls.score_account(self.con, 1, "2026-12-02")
        self.assertFalse(any("inbound_interest" in r for r in reasons))


class Finance(unittest.TestCase):
    def test_scenarios_ordered(self):
        s = [fm.summarize(x, fm.run(x)) for x in fm.SCENARIOS]
        self.assertLess(s[0]["revenue_y2"], s[1]["revenue_y2"])
        self.assertLess(s[1]["revenue_y2"], s[2]["revenue_y2"])


if __name__ == "__main__":
    unittest.main()
