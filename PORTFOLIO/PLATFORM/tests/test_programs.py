"""Content checks on every program in the real registry (PLATFORM/programs.json)."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.programs import load_program  # noqa: E402
import json  # noqa: E402

REG = json.loads((ROOT / "programs.json").read_text())
PROGRAMS = [load_program((ROOT / e["content"]).resolve()) for e in REG["programs"]]


class Content(unittest.TestCase):
    def test_programs(self):
        self.assertGreaterEqual(len(PROGRAMS), 2)
        self.assertEqual(len({p.slug for p in PROGRAMS}), len(PROGRAMS))
        self.assertEqual(len({p.code for p in PROGRAMS}), len(PROGRAMS))
        for p in PROGRAMS:
            with self.subTest(p.slug):
                for m in p.modules:
                    self.assertNotIn("being written", m["html"], f"{p.slug} module {m['n']} has no lesson")
                    self.assertGreaterEqual(len(p.module_items(m["n"])), p.module_quiz_items,
                                            f"{p.slug} module {m['n']} has too few items")
                    for href in re.findall(rf'href="/files/{p.slug}/([^"]+)"', m["html"]):
                        self.assertTrue((p.worksheets / href).exists(), f"missing worksheet {href}")
                for q in p.bank.values():
                    self.assertTrue(set(q["correct"]) <= set(q["options"]), q["id"])
                    self.assertRegex(q["objective"], r"^LO\d+\.\d+$")
                    self.assertRegex(q["id"], r"^[A-Z]+-[A-Z0-9]+-\d+$")
                self.assertGreaterEqual(len(p.draw_final()), p.final_items)
                self.assertNotIn("draft", p.public_version)
                for label, price in p.price_rows:  # the public price list must match what checkout charges
                    self.assertEqual(p.price_for(int(label.split("\u2013")[0].split(" ")[0])), price, p.slug)
        by = {p.slug: p for p in PROGRAMS}
        if "ai-literacy" in by:
            self.assertEqual(by["ai-literacy"].price_rows, [("1\u20134 seats", 129), ("5\u201324 seats", 99), ("25\u201349 seats", 79)])


if __name__ == "__main__":
    unittest.main()
