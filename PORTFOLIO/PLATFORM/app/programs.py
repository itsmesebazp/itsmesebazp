"""Program registry: every certificate program the platform hosts.

Each program lives in its own business folder (for example PORTFOLIO/01_DPCERT_RESPONSIBLE_AI):

    course/program.json        slug, code, title, version, status, pass mark, item counts, module titles, marketing copy,
                               optional cert_statement (appended to the certificate statement)
    course/landing.html        optional: the program's own marketing page (extends site_base.html)
    site/lessons/mNN.html      one lesson per module. Shorthand: [[Art. 5]] -> citation chip, [[?]] -> "verify" flag
    site/worksheets/*.csv      optional downloads, linked from lessons as /templates/<file>
    data/question_bank.json    items with an "objective" of the form LO<module>.<n>

Study time is computed, never typed in: 200 words per minute of lesson text, plus each exercise's
data-minutes, plus 1.5 minutes per quiz and final question.
"""
from __future__ import annotations

import json
import math
import os
import random
import re
from dataclasses import dataclass, field
from pathlib import Path

PLATFORM = Path(__file__).resolve().parent.parent
STATUS_LABELS = {"live": "Enrolling now", "draft": "Pilot", "coming-soon": "Coming soon"}


def cite(t: str) -> str:
    return f'<span class="cite">{t}</span>'


VERIFY = '<span class="verify">verify</span>'


def expand(text: str) -> str:
    text = text.replace("[[?]]", VERIFY)
    return re.sub(r"\[\[(.+?)\]\]", lambda m: cite(m.group(1)), text)


def option_order(q: dict) -> list[tuple[str, str, str]]:
    """Answer options in display order: [(shown letter, stored key, text), ...].

    The order is a fixed hash of the question id and each key, so it is the same on the quiz and on
    the results page, and the correct answer's position no longer follows the stored letter (banks
    written with most answers under A or B can't be passed by always picking one letter). Grading
    still uses the stored keys; only the letters shown to the learner change.
    """
    import hashlib
    keys = sorted(q["options"], key=lambda k: hashlib.sha256(f"{q['id']}|{k}".encode()).hexdigest())
    return [(chr(65 + i), k, q["options"][k]) for i, k in enumerate(keys)]


def prep_lesson(raw: str):
    """Number the h2 headings for the table of contents and collect the citations."""
    toc = []

    def h2(m):
        n = len(toc) + 1
        toc.append((f"s{n}", re.sub(r"<[^>]+>", "", m.group(1))))
        return f'<h2 id="s{n}" data-n="{n}">{m.group(1)}</h2>'

    out = re.sub(r"<h2>(.*?)</h2>", h2, raw)
    cites = list(dict.fromkeys(re.findall(r'<span class="cite">(.*?)</span>', raw)))
    return out, toc, cites


def spread(pool, k):
    """Pick k items, cycling through learning objectives so each is represented before any repeats."""
    by_lo = {}
    for q in random.sample(pool, len(pool)):
        by_lo.setdefault(q["objective"], []).append(q)
    groups, picked = list(by_lo.values()), []
    random.shuffle(groups)
    while len(picked) < min(k, len(pool)):
        for g in groups:
            if g and len(picked) < k:
                picked.append(g.pop())
    return picked


@dataclass
class Program:
    slug: str
    code: str
    title: str
    short: str
    version: str
    status: str
    pass_mark: float
    module_quiz_items: int
    final_items: int
    tagline: str
    summary: str
    audience: str
    frameworks: list
    price_from: str
    content_dir: Path
    cert_line: str = ""
    cert_statement: str = ""
    access_period: str = "12 months"
    external_exam: dict = field(default_factory=dict)
    checkout: dict = field(default_factory=dict)  # {"seat_price_usd": 575, "min_seats": 5, "min_order_usd": 2500}
    color: str = "#0b8a71"
    icon: str = "book"
    diagnostic: list = field(default_factory=list)  # item ids reserved for the free public diagnostic
    page: dict = field(default_factory=dict)  # optional marketing copy for the public course page (program.json "page")
    modules: list = field(default_factory=list)
    bank: dict = field(default_factory=dict)

    # ---------------------------------------------------------------- derived
    @property
    def base(self) -> str:
        return f"/learn/{self.slug}"

    @property
    def exam_on(self) -> bool:
        """True when the program's built-in third-party exam step is switched on (program.json external_exam)."""
        return bool(self.external_exam.get("enabled")) and self.external_exam.get("mode") in ("voucher", "dashboard", "link")

    @property
    def seat_price(self) -> int:
        """Self-serve price per seat in whole USD (0 = no online checkout for this program)."""
        return int(self.checkout.get("seat_price_usd") or 0)

    @property
    def tiers(self) -> list:
        """Volume price tiers as [(from_seats, usd_per_seat), ...], lowest first; the first is the list price.
        program.json: "checkout": {"seat_price_usd": 495, "tiers": [[10, 445], [25, 395]], ...}"""
        extra = sorted((int(n), int(p)) for n, p in (self.checkout.get("tiers") or []))
        return [(1, self.seat_price)] + extra if self.seat_price else []

    def price_for(self, seats: int) -> int:
        """Per-seat price in whole USD for an order of this many seats."""
        price = 0
        for n, p in self.tiers:
            if seats >= n:
                price = p
        return price

    @property
    def access_days(self) -> int:
        """Length of a seat's access from enrolment, from access_period such as "12 months" or "90 days"."""
        m = re.match(r"\s*(\d+)\s*(day|week|month|year)", self.access_period.lower())
        if not m:
            return 365
        n, unit = int(m.group(1)), m.group(2)
        return round(n * {"day": 1, "week": 7, "month": 365 / 12, "year": 365}[unit])

    @property
    def sim_minutes(self) -> int:
        """Time limit for the timed practice simulation of the final (the real final is untimed)."""
        return math.ceil(self.final_items * 1.5)

    @property
    def max_online_seats(self) -> int:
        """Largest order the online checkout takes; bigger orders are quoted by email."""
        return int(self.checkout.get("max_online_seats") or 500)

    @property
    def min_seats(self) -> int:
        """Fewest seats an online order may have: the larger of min_seats and what min_order_usd implies."""
        n = int(self.checkout.get("min_seats") or 1)
        if self.seat_price and self.checkout.get("min_order_usd"):
            n = max(n, -(-int(self.checkout["min_order_usd"]) // self.seat_price))
        return n

    @property
    def n_modules(self) -> int:
        return len(self.modules)

    @property
    def mod(self) -> dict:
        return {m["n"]: m for m in self.modules}

    @property
    def pass_pct(self) -> int:
        return round(self.pass_mark * 100)

    @property
    def status_label(self) -> str:
        return STATUS_LABELS.get(self.status, self.status)

    @property
    def total_minutes(self) -> float:
        return sum(m["minutes"] for m in self.modules) + 1.5 * (
            sum(m["qcount"] for m in self.modules) + self.final_items)

    @property
    def lesson_minutes(self) -> int:
        return sum(m["minutes"] for m in self.modules)

    @property
    def quiz_minutes(self) -> int:
        return round(1.5 * sum(m["qcount"] for m in self.modules))

    @property
    def final_minutes(self) -> int:
        return round(1.5 * self.final_items)

    @property
    def public_version(self) -> str:
        """The version as buyers see it on public pages: no "-draft" suffix (certificates keep the full version)."""
        return re.sub(r"-draft$", "", self.version)

    @property
    def price_rows(self) -> list:
        """Seat prices for the public page, from the checkout settings: [(seats label, usd per seat), ...]."""
        tiers = [(max(n, self.min_seats), p) for n, p in self.tiers]
        tiers = [t for i, t in enumerate(tiers) if i + 1 == len(tiers) or tiers[i + 1][0] > t[0]]
        rows = []
        for i, (n, p) in enumerate(tiers):
            if n > self.max_online_seats:
                break
            top = min(tiers[i + 1][0] - 1, self.max_online_seats) if i + 1 < len(tiers) else self.max_online_seats
            label = f"{n} seat" if n == top == 1 else f"{n}\u2013{top} seats" if top > n else f"{n} seats"
            rows.append((label, p))
        return rows

    @property
    def total_hours(self) -> str:
        return f"{round(self.total_minutes / 30) / 2:g}"

    @property
    def worksheets(self) -> Path:
        return self.content_dir / "site" / "worksheets"

    @property
    def glossary(self) -> list:
        """Optional data/glossary.json: [{term, definition, ref_id, pinpoint, module}], sorted by term."""
        f = self.content_dir / "data" / "glossary.json"
        return json.loads(f.read_text())["terms"] if f.exists() else []

    @property
    def landing(self) -> Path:
        return self.content_dir / "course" / "landing.html"

    # ---------------------------------------------------------------- questions
    def module_items(self, n: int):
        # items reserved for the public diagnostic are never used in quizzes, practice or the final
        return [q for q in self.bank.values() if q["objective"].startswith(f"LO{n}.") and q["id"] not in self.diagnostic]

    def draw_module_quiz(self, n: int):
        qs = spread(self.module_items(n), self.module_quiz_items)
        random.shuffle(qs)
        return qs

    def draw_final(self):
        """final_items questions spread evenly across the modules (and their objectives), in random order."""
        per, extra = divmod(self.final_items, self.n_modules)
        order = random.sample([m["n"] for m in self.modules], self.n_modules)
        chosen = []
        for i, n in enumerate(order):
            chosen += spread(self.module_items(n), per + (1 if i < extra else 0))
        short = self.final_items - len(chosen)
        if short > 0:
            rest = [q for q in self.bank.values() if q not in chosen and q["id"] not in self.diagnostic]
            chosen += random.sample(rest, min(short, len(rest)))
        random.shuffle(chosen)
        return [q["id"] for q in chosen]


def load_program(content_dir: Path) -> Program:
    meta = json.loads((content_dir / "course" / "program.json").read_text())
    bank = {q["id"]: q for q in json.loads((content_dir / "data" / "question_bank.json").read_text())["items"]}
    p = Program(content_dir=content_dir, bank=bank, **{k: meta[k] for k in (
        "slug", "code", "title", "short", "version", "status", "pass_mark", "module_quiz_items", "final_items",
        "tagline", "summary", "audience", "frameworks", "price_from")}, cert_line=meta.get("cert_line", ""),
                cert_statement=meta.get("cert_statement", ""),
                access_period=meta.get("access_period", "12 months"),
                external_exam=meta.get("external_exam", {}), checkout=meta.get("checkout", {}),
                color=meta.get("color", "#0b8a71"), icon=meta.get("icon", "book"),
                diagnostic=[i for i in meta.get("diagnostic_items", []) if i in bank], page=meta.get("page", {}))
    for m in meta["modules"]:
        f = content_dir / "site" / "lessons" / f"m{m['n']:02d}.html"
        raw = expand(f.read_text(encoding="utf-8")) if f.exists() else "<p>This lesson is being written.</p>"
        raw = raw.replace('href="/templates/', f'href="/files/{p.slug}/')
        words = len(re.sub(r"<[^>]+>", " ", raw).split())
        ex = sum(int(x) for x in re.findall(r'data-minutes="(\d+)"', raw))
        html_, toc, cites = prep_lesson(raw)
        p.modules.append(dict(n=m["n"], title=m["title"], html=html_, toc=toc, cites=cites, words=words,
                              exercise_minutes=ex, minutes=max(5, math.ceil((words / 200 + ex) / 5) * 5)))
    if not p.cert_line:
        p.cert_line = f"{len(p.modules)} modules with graded quizzes and a final assessment."
    for m in p.modules:
        m["qcount"] = min(p.module_quiz_items, len(p.module_items(m["n"])))
    return p


def load_all() -> dict[str, Program]:
    reg_file = Path(os.environ.get("PROGRAMS_FILE", PLATFORM / "programs.json"))
    reg = json.loads(reg_file.read_text())
    out = {}
    for entry in reg["programs"]:
        p = load_program((reg_file.parent / entry["content"]).resolve())
        if p.slug in out:
            raise ValueError(f"duplicate program slug {p.slug}")
        out[p.slug] = p
    return out
