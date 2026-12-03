"""The static main site builds, links every program and sends sign-in/verify to the app."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
os.environ["PROGRAMS_FILE"] = str(ROOT / "tests" / "fixtures" / "programs.json")
os.environ.setdefault("DB_PATH", tempfile.mktemp(suffix=".db"))

import build  # noqa: E402


class Site(unittest.TestCase):
    def test_build(self):
        out = Path(tempfile.mkdtemp()) / "dist"
        build.build("https://learn.example.com", out)
        home = (out / "index.html").read_text()
        for slug in ("ai-governance", "demo"):
            self.assertTrue((out / slug / "index.html").exists())
            self.assertIn(f'href="/{slug}"', home)
        self.assertIn('href="https://learn.example.com/signin"', home)
        self.assertNotIn("{{", home)
        self.assertIn("/verify/* https://learn.example.com/verify/:splat", (out / "_redirects").read_text())
        self.assertTrue((out / "static" / "app.css").exists())
        for name in ("terms", "privacy", "refunds"):
            page = (out / "legal" / name / "index.html").read_text()
            self.assertIn("Draft.", page)  # stays a draft until LEGAL_FINAL=1
            self.assertNotIn("{{", page)
            self.assertIn(f'href="/legal/{name}"', home)
        prog = (out / "ai-governance" / "index.html").read_text()
        self.assertIn("access", prog)
        self.assertIn('href="/legal/refunds"', prog)


if __name__ == "__main__":
    unittest.main()
