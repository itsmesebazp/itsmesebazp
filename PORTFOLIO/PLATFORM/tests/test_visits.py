"""Visit counts, robots.txt, sitemap and link-preview tags."""
import os
import tempfile
import unittest

os.environ.setdefault("DB_PATH", tempfile.mktemp(suffix=".db"))
os.environ["OWNER_KEY"] = os.environ.get("OWNER_KEY") or "test-owner-key"

from fastapi.testclient import TestClient  # noqa: E402
from app import main  # noqa: E402

BROWSER = {"user-agent": "Mozilla/5.0 (Macintosh) Safari/605.1"}


class Visits(unittest.TestCase):
    def setUp(self):
        self.c = TestClient(main.app)
        con = main.db()
        con.execute("DELETE FROM page_views")
        con.commit()
        self.slug = next(p.slug for p in main.PROGRAMS.values() if p.status == "live")

    def counts(self):
        return {(r["path"], r["src"]): r["n"] for r in main.db().execute("SELECT path, src, n FROM page_views")}

    def test_counts_people_by_source_and_skips_bots(self):
        self.c.get(f"/{self.slug}?src=email", headers=BROWSER)
        self.c.get(f"/{self.slug}?src=email", headers=BROWSER)
        self.c.get("/", headers={**BROWSER, "referer": "https://www.linkedin.com/feed/"})
        self.c.get("/", headers=BROWSER)
        self.c.get("/", headers={"user-agent": "Googlebot/2.1"})
        self.c.get(f"/{self.slug}?src=<script>", headers=BROWSER)
        n = self.counts()
        self.assertEqual(n[(f"/{self.slug}", "email")], 2)
        self.assertEqual(n[("/", "linkedin.com")], 1)
        self.assertEqual(n[("/", "direct")], 1)
        self.assertEqual(n[(f"/{self.slug}", "script")], 1)  # sanitised
        self.assertEqual(sum(n.values()), 5)  # bot not counted

    def test_owner_report_is_owner_only(self):
        self.c.get(f"/{self.slug}?src=email", headers=BROWSER)
        self.assertEqual(self.c.get("/owner/visits").status_code, 403)
        r = self.c.post("/owner/visits", data={"key": os.environ["OWNER_KEY"]})
        self.assertEqual(r.status_code, 200)
        self.assertIn("email", r.text)
        self.assertIn("Checkouts started", r.text)

    def test_robots_sitemap_favicon(self):
        r = self.c.get("/robots.txt")
        self.assertIn("Disallow: /owner", r.text)
        self.assertIn("Sitemap:", r.text)
        s = self.c.get("/sitemap.xml").text
        self.assertIn(f"/{self.slug}</loc>", s)
        self.assertNotIn("/owner", s)
        self.assertEqual(self.c.get("/favicon.ico").headers["content-type"], "image/svg+xml")

    def test_link_preview_tags(self):
        h = self.c.get(f"/{self.slug}", headers=BROWSER).text
        self.assertIn('property="og:title"', h)
        self.assertIn('rel="canonical"', h)
        self.assertNotIn("?src", h.split('rel="canonical" href="')[1].split('"')[0])


if __name__ == "__main__":
    unittest.main()
