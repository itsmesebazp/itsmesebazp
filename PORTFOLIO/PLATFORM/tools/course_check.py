#!/usr/bin/env python3
"""Mechanical checks on one course before it goes live. Read-only; prints a report.

    python3 tools/course_check.py <slug or course folder> [--strict]

Checks: main-site keys in program.json, status/version labels, forbidden claim words,
question counts per module vs quiz/final sizes, correct-answer spread across A-D,
source-register IDs (exist, not UNVERIFIED), [[?]] "verify" flags in lessons, lesson and
worksheet files, computed course length. Judgment checks (accuracy, tone, legal framing)
are for the course-content-reviewer agent. Exit code 1 if any FAIL (or WARN with --strict).
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

PLATFORM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PLATFORM))
from app.programs import load_program, option_order  # noqa: E402

CONTRACT_KEYS = ["slug", "title", "summary", "audience", "frameworks", "modules", "checkout", "access_period", "pass_mark"]
FORBIDDEN = re.compile(r"\b(certified|accredited|accreditation|certification|approved by)\b", re.I)

results: list[tuple[str, str]] = []


def note(level: str, msg: str) -> None:
    results.append((level, msg))


def find_course(arg: str) -> Path:
    p = Path(arg)
    if (p / "course" / "program.json").exists():
        return p.resolve()
    reg = json.loads((PLATFORM / "programs.json").read_text())["programs"]
    for e in reg:
        d = (PLATFORM / e["content"]).resolve()
        if json.loads((d / "course" / "program.json").read_text()).get("slug") == arg:
            return d
    sys.exit(f"No course with slug or folder {arg!r} (see PLATFORM/programs.json).")


def find_register(course: Path) -> Path | None:
    for d in [course, *course.parents]:
        f = d / "21_SOURCE_REGISTER.md"
        if f.exists():
            return f
        if d.name == "PORTFOLIO":
            break
    return None


def parse_register(f: Path) -> dict[str, str]:
    rows = {}
    for line in f.read_text().splitlines():
        line = line.lstrip("> ").strip()
        m = re.match(r"\|\s*\**(S\d+[a-z]?)\**\s*\|", line)
        if m:
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows[m.group(1)] = cells[3] if len(cells) > 3 else ""
    return rows


SELF = re.compile(r"\b(this course|our course|the course|our certificate|your certificate|this program|our program|Equality Consultation|you('ll| will)? (be|become|get|earn)|learners? (are|become|get|earn)|graduates?)\b", re.I)
NEGATED = re.compile(r"\b(not|never|no|isn't|is not|nor)\b[^.]{0,60}$", re.I)


def scan_words(label: str, text: str) -> None:
    """Forbidden words are FAIL only when they look like a claim about our own course; a negation
    ("not accredited") or teaching about other bodies ("certification bodies") is counted, not failed."""
    other = 0
    for m in FORBIDDEN.finditer(text):
        before = text[max(0, m.start() - 120): m.start()]
        ctx = text[max(0, m.start() - 90): m.end() + 60].replace("\n", " ").strip()
        if SELF.search(before[-90:] + text[m.end(): m.end() + 40]) and not NEGATED.search(before[-70:]):
            note("FAIL", f"{label}: '{m.group()}' may be a claim about our course: …{ctx}…")
        else:
            other += 1
    if other:
        note("INFO", f"{label}: {other} mention(s) of certification/accreditation about other bodies or negated (reviewer: skim)")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    if not args:
        sys.exit(__doc__)
    course = find_course(args[0])
    meta = json.loads((course / "course" / "program.json").read_text())
    print(f"Course: {meta.get('title')} ({meta.get('slug')})  folder: {course.relative_to(PLATFORM.parent)}")

    # 1. main-site contract and labels
    for k in CONTRACT_KEYS:
        if k not in meta:
            note("FAIL", f"program.json is missing main-site key '{k}'")
    if any("equalityconsultation.com" in json.dumps(meta[k]) for k in meta if k != "page"):
        note("FAIL", "program.json contains an equalityconsultation.com URL (main-site rule)")
    if meta.get("status") == "draft":
        note("WARN", "status is 'draft' (public label 'Pilot')")
    note("INFO", f"status: {meta.get('status')}, version: {meta.get('version')}")
    if str(meta.get("version", "")).endswith("-draft"):
        note("WARN", f"version '{meta['version']}' ends in -draft (printed on certificates)")

    # 2. forbidden words: program.json, lessons, worksheets, landing page
    scan_words("program.json", json.dumps({k: v for k, v in meta.items()}, ensure_ascii=False))
    for f in sorted([*(course / "site" / "lessons").glob("*"), *(course / "site" / "worksheets").glob("*")]):
        if f.is_file() and f.suffix in (".html", ".csv", ".md", ".txt"):
            scan_words(str(f.relative_to(course)), f.read_text(errors="ignore"))
    landing = course / "course" / "landing.html"
    if landing.exists():
        scan_words("course/landing.html", landing.read_text())

    # 3. question bank
    items = json.loads((course / "data" / "question_bank.json").read_text())["items"]
    scan_words("question_bank.json", json.dumps(items, ensure_ascii=False))
    mods = meta.get("modules", [])
    per_mod = collections.Counter()
    for q in items:
        m = re.match(r"LO(\d+)\.", q.get("objective", ""))
        per_mod[int(m.group(1)) if m else 0] += 1
        opts, corr = q.get("options", {}), q.get("correct", [])
        if not corr or any(c not in opts for c in corr):
            note("FAIL", f"{q.get('id')}: correct answer {corr} not among options {list(opts)}")
        if len(set(opts.values())) != len(opts):
            note("FAIL", f"{q.get('id')}: duplicate option text")
        if not q.get("explanation"):
            note("WARN", f"{q.get('id')}: no explanation")
    ids = [q.get("id") for q in items]
    for d in [i for i, c in collections.Counter(ids).items() if c > 1]:
        note("FAIL", f"duplicate question id {d}")
    quiz_n, final_n = meta.get("module_quiz_items", 0), meta.get("final_items", 0)
    for m in mods:
        n = per_mod.get(m["n"], 0)
        lvl = "FAIL" if n < quiz_n else ("WARN" if n < 2 * quiz_n else "OK")
        note(lvl, f"Module {m['n']}: {n} questions (quiz draws {quiz_n}; want at least {2 * quiz_n} so retakes differ)")
    if per_mod.get(0):
        note("FAIL", f"{per_mod[0]} questions have no LO<module>.<n> objective")
    if len(items) < final_n:
        note("FAIL", f"bank has {len(items)} questions, final needs {final_n}")
    single = [q for q in items if len(q.get("correct", [])) == 1]
    # What learners see: options are shown in the platform's fixed shuffled order (programs.option_order).
    spread = collections.Counter(next(l for l, k, _ in option_order(q) if k == q["correct"][0]) for q in single)
    stored = collections.Counter(q["correct"][0] for q in single)
    if single:
        letters = [chr(65 + i) for i in range(max(len(q.get("options", {})) for q in single))]
        top = max(spread.values()) / len(single)
        fair = 1 / max(len(letters), 1)
        msg = f"correct-answer spread as shown to learners (single-answer, {len(single)}): " + ", ".join(f"{k} {spread.get(k, 0)}" for k in letters)
        msg += "  (stored: " + ", ".join(f"{k} {stored.get(k, 0)}" for k in sorted(stored)) + ")"
        # A skew in what is shown would let learners pass by guessing one letter.
        note("FAIL" if top >= fair + 0.20 else "WARN" if top >= fair + 0.10 else "OK", msg)

    # Length cue: if the right answer is usually the longest (or shortest) option, learners can pass by
    # picking on length alone; shuffling the order doesn't help.
    if single:
        def is_extreme(q, pick):
            lens = sorted(len(v) for v in q["options"].values())
            c = len(q["options"][q["correct"][0]])
            return c == pick(lens) and lens.count(c) == 1
        for name, pick in (("longest", max), ("shortest", min)):
            rate = sum(is_extreme(q, pick) for q in single) / len(single)
            lvl = "FAIL" if rate >= 0.5 else "WARN" if rate >= 0.35 else "OK"
            note(lvl, f"right answer is the {name} option in {rate:.0%} of single-answer questions (aim under 35%; pass mark {meta.get('pass_mark', 0):.0%})")

    # 4. sources
    reg_file = find_register(course)
    if not reg_file:
        note("WARN", "no 21_SOURCE_REGISTER.md found for this business")
    else:
        reg = parse_register(reg_file)
        used = collections.Counter()
        missing_src = 0
        for q in items:
            sid = (q.get("source") or {}).get("source_register", "")
            if not sid:
                missing_src += 1
            for s in re.findall(r"S\d+[a-z]?", sid):
                used[s] += 1
        for s in sorted(used):
            status = reg.get(s)
            if status is None:
                note("FAIL", f"source {s} (used by {used[s]} questions) is not in {reg_file.name}")
            elif "UNVERIFIED" in status.upper():
                partly = re.search(r"VERIFIED-(PRIMARY|SECONDARY)", status.upper())
                note("WARN" if partly else "FAIL", f"source {s} (used by {used[s]} questions) is {'partly ' if partly else ''}UNVERIFIED in the register; check the questions rely only on the verified part")
        if missing_src:
            note("WARN", f"{missing_src} of {len(items)} questions have no source_register ID (lesson-sourced; reviewer checks the lesson's claims)")
        lessons_text = " ".join(f.read_text() for f in (course / "site" / "lessons").glob("m*.html"))
        for s in sorted(set(re.findall(r"\bS\d+[a-z]?\b", lessons_text))):
            if s in reg and "UNVERIFIED" in reg[s].upper():
                note("FAIL", f"lesson cites {s}, which is UNVERIFIED in the register")

    # 5. lessons, worksheets, verify flags, length
    for m in mods:
        f = course / "site" / "lessons" / f"m{m['n']:02d}.html"
        if not f.exists():
            note("FAIL", f"missing lesson file {f.relative_to(course)}")
        elif "[[?]]" in f.read_text():
            note("FAIL", f"{f.relative_to(course)} still has [[?]] 'verify' flags (shown to learners)")
    ws = course / "site" / "worksheets"
    for f in sorted(ws.glob("*")) if ws.exists() else []:
        lessons_all = " ".join(x.read_text() for x in (course / "site" / "lessons").glob("*.html"))
        if f.name not in lessons_all:
            note("WARN", f"worksheet {f.name} is not linked from any lesson")
    try:
        p = load_program(course)
        note("INFO", f"computed length: about {p.total_hours} hours (lessons {p.lesson_minutes} min, quizzes {p.quiz_minutes} min, final {p.final_minutes} min). Compare with what outreach emails promise.")
        if getattr(p, "price_rows", None):
            note("INFO", "public prices: " + "; ".join(f"{a} ${b}" for a, b in p.price_rows))
    except Exception as e:  # loader errors mean the platform can't show the course
        note("FAIL", f"platform loader failed: {type(e).__name__}: {e}")

    order = {"FAIL": 0, "WARN": 1, "INFO": 2, "OK": 3}
    for lvl, msg in sorted(results, key=lambda r: order[r[0]]):
        print(f"[{lvl}] {msg}")
    fails = sum(1 for l, _ in results if l == "FAIL")
    warns = sum(1 for l, _ in results if l == "WARN")
    print(f"\n{fails} FAIL, {warns} WARN")
    return 1 if fails or (strict and warns) else 0


if __name__ == "__main__":
    raise SystemExit(main())
