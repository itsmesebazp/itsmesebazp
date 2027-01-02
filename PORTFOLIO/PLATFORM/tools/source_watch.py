#!/usr/bin/env python3
"""Source watch (handoff §7 and §16; job J-08): notice when an official source behind a course changes.

    python3 tools/source_watch.py --business ../01_DPCERT_RESPONSIBLE_AI            # check and report
    python3 tools/source_watch.py --business ../01_DPCERT_RESPONSIBLE_AI --accept   # record current pages as reviewed

For every entry in data/reference_library.json it fetches the official URL (or `watch_url`, a machine-readable
mirror of the same official text, when the main site blocks automated requests), reduces the page to its text,
and compares a fingerprint with the last reviewed one in data/source_watch.json. It writes
reports/SOURCE_WATCH.md listing changed and unreachable sources and the questions and glossary terms that
cite each one, so a person knows what to re-check.

EU Official Journal texts never change (amendments are new acts) and EUR-Lex blocks automated requests, so EU
sources show as "check by hand": look at the consolidated-versions tab on EUR-Lex monthly (22_ runbook).
A changed page is a prompt to look, not proof that the law changed (sites also change menus and dates).
Nothing in the course is edited automatically: content changes follow the change-control process in 20_.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

USER_AGENT = "source-watch/1.0 (course content review)"


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        if r.status != 200:  # e.g. 202 from a bot challenge page: fingerprinting it would be meaningless
            raise RuntimeError(f"HTTP {r.status} (not the page itself)")
        return r.read(3_000_000).decode(r.headers.get_content_charset() or "utf-8", errors="replace")


def fingerprint(page: str) -> str:
    text = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", page, flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\s+", " ", text).strip().lower()
    return hashlib.sha256(text.encode()).hexdigest()


def usage(business: Path) -> dict:
    """{ref_id: {"items": n, "terms": [...]}} so the report says what each source supports."""
    bank = json.loads((business / "data" / "question_bank.json").read_text())["items"]
    items = Counter(q["source"]["ref_id"] for q in bank)
    gl = business / "data" / "glossary.json"
    terms = {}
    for t in (json.loads(gl.read_text())["terms"] if gl.exists() else []):
        terms.setdefault(t["ref_id"], []).append(t["term"])
    return {r: dict(items=items.get(r, 0), terms=terms.get(r, [])) for r in set(items) | set(terms)}


def run(business: Path, accept: bool = False, fetcher=fetch, today: str | None = None) -> dict:
    today = today or date.today().isoformat()
    refs = json.loads((business / "data" / "reference_library.json").read_text())
    state_file = business / "data" / "source_watch.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    used = usage(business)
    changed, failed, new, same, no_url = [], [], [], [], []
    for r in refs:
        rid, url = r["ref_id"], r.get("watch_url") or r.get("url")
        if not url or not url.startswith(("http://", "https://")):
            no_url.append(dict(ref=r))  # placeholder such as "UNVERIFIED": a person must find the official page
            continue
        try:
            fp = fingerprint(fetcher(url))
        except Exception as e:  # network errors, blocked sites: report, never guess
            failed.append(dict(ref=r, error=repr(e)[:160]))
            continue
        prev = state.get(rid)
        if prev is None:
            new.append(dict(ref=r))
        elif prev["fingerprint"] != fp:
            changed.append(dict(ref=r, since=prev["reviewed"]))
        else:
            same.append(dict(ref=r))
        if accept or prev is None:
            state[rid] = dict(url=url, fingerprint=fp, reviewed=today)
    state_file.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")
    report = render(today, changed, failed, new, same, used, accepted=accept, no_url=no_url)
    (business / "reports").mkdir(exist_ok=True)
    (business / "reports" / "SOURCE_WATCH.md").write_text(report)
    return dict(changed=changed, failed=failed, new=new, same=same, no_url=no_url, report=report)


def render(today, changed, failed, new, same, used, accepted=False, no_url=()) -> str:
    def line(x, extra=""):
        r = x["ref"]
        u = used.get(r["ref_id"], dict(items=0, terms=[]))
        what = f"{u['items']} questions" + (f"; glossary: {', '.join(u['terms'])}" if u["terms"] else "")
        return f"| {r['ref_id']} | {r['title']} | {what} | {extra} |"
    out = [f"# Source watch: {today}", "",
           "A changed page means **look**, not that the law changed. Re-read the source, then follow the change "
           "process in `20_CONTINUOUS_IMPROVEMENT.md` (version bump, lessons, questions, glossary, `21_` register). "
           "When reviewed, run with `--accept`." + (" **This run accepted all current pages as reviewed.**" if accepted else ""),
           "", f"Changed: {len(changed)} · Unreachable: {len(failed)} · New baseline: {len(new)} · Unchanged: {len(same)} · No official URL: {len(no_url)}", ""]
    hdr = ["| Source | Title | Used by | Note |", "|---|---|---|---|"]
    if changed:
        out += ["## Changed since last review", *hdr, *[line(x, f"last reviewed {x['since']}") for x in changed], ""]
    if failed:
        out += ["## Could not check (check by hand)", *hdr, *[line(x, x["error"].replace("|", "/")) for x in failed], ""]
    if no_url:
        out += ["## No official URL recorded (find and verify it)", *hdr, *[line(x, x["ref"].get("url") or "none") for x in no_url], ""]
    if new:
        out += ["## First fingerprint recorded", *hdr, *[line(x) for x in new], ""]
    return "\n".join(out) + "\n"


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--business", required=True)
    ap.add_argument("--accept", action="store_true", help="record current pages as reviewed (after a person checked)")
    a = ap.parse_args(argv)
    res = run(Path(a.business), a.accept)
    print(f"changed {len(res['changed'])}, unreachable {len(res['failed'])}, new {len(res['new'])}, "
          f"unchanged {len(res['same'])}, no URL {len(res['no_url'])} → {a.business}/reports/SOURCE_WATCH.md")


if __name__ == "__main__":
    cli()
