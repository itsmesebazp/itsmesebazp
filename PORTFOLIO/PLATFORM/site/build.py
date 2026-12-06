#!/usr/bin/env python3
"""Build the OLD static marketing pages as a local preview only. NOT deployed: the main site (equalityconsultation.com) is a separate project (owner, 2026-12-06; see DEPLOY.md §3).

    python3 site/build.py --learn https://learn.equalityconsultation.com     (from PORTFOLIO/PLATFORM)

It renders the same templates the app uses, so the home page and every program page look identical in
both places: dist/index.html, dist/<program-slug>/index.html, dist/404.html and dist/static/.
Sign-in and certificate verification live in the app; dist/_redirects sends /signin and /verify/* there,
so a printed link such as equalityconsultation.com/verify/EC-AIG-2027-7KQ2MX also works.

Cloudflare Pages settings (see PLATFORM/DEPLOY.md): root directory `PORTFOLIO`, build command
`pip install -r requirements.txt && python3 PLATFORM/site/build.py`, output directory `PLATFORM/site/dist`.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

PLATFORM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLATFORM))
os.environ.setdefault("DB_PATH", ":memory:")


def build(learn: str, out: Path) -> list[Path]:
    from app import main  # imported late so PROGRAMS_FILE / env overrides apply

    learn = learn.rstrip("/")
    env = main.templates.env
    common = dict(LEARN=learn, STATIC="/static")
    if out.exists():
        shutil.rmtree(out)
    (out / "static").mkdir(parents=True)
    written = []

    def page(path: Path, template: str, **ctx):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(env.get_template(template).render(**common, **ctx), encoding="utf-8")
        written.append(path)

    page(out / "index.html", "home.html", **main.home_ctx())
    for P in main.PROGRAMS.values():
        page(out / P.slug / "index.html", main.program_template(P), **main.program_page_ctx(P))
        if P.glossary:
            page(out / P.slug / "glossary" / "index.html", "glossary.html", layout="site_base.html", **main.glossary_ctx(P))
    page(out / "help" / "index.html", "help.html")
    for name in main.LEGAL_PAGES:
        page(out / "legal" / name / "index.html", f"legal/{name}.html")
    page(out / "404.html", "message.html", heading="Page not found", badge="search", tone="bad", eyebrow="Error 404",
         body="We couldn't find that page.", cta_href="/", cta_label="Go to home page")
    for f in (main.APP_DIR / "static").glob("*"):
        if f.is_file():
            shutil.copy2(f, out / "static" / f.name)
    (out / "_redirects").write_text(
        f"/signin {learn}/signin 302\n/verify {learn}/verify 302\n/verify/* {learn}/verify/:splat 302\n"
        f"/learn {learn}/learn 302\n/learn/* {learn}/learn/:splat 302\n"
        + "".join(f"/{P.slug}/diagnostic {learn}/{P.slug}/diagnostic 302\n" for P in main.PROGRAMS.values() if P.diagnostic))
    (out / "_headers").write_text(
        "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  X-Frame-Options: DENY\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n"
        "/static/*\n  Cache-Control: public, max-age=86400\n")
    return written


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--learn", default=os.environ.get("LEARN_URL", "https://learn.equalityconsultation.com"),
                    help="public URL of the learning app")
    ap.add_argument("--out", default=str(PLATFORM / "site" / "dist"))
    a = ap.parse_args()
    files = build(a.learn, Path(a.out))
    print(f"built {len(files)} pages into {a.out}")
