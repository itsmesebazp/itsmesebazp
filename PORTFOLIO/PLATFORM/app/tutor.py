"""Course tutor (handoff §10F): answers a learner's question from the course's own lessons and glossary only.

Off unless TUTOR_ON=1 and the Anthropic SDK has credentials (ANTHROPIC_API_KEY on the server, added through the
host's secret settings, never in the repo). Every answer is split into labelled parts so the learner can tell:
  official   what a law or standard says, with the article or clause from the course excerpt
  course     the course's own explanation
  recommend  a recommended practice (not a legal requirement)
  unverified an interpretation or anything the excerpts don't settle
The tutor never states certification or exam requirements of any credential body, and says so when asked.

Harness: the model stays fixed; the instructions and retrieval settings around it live in tutor_harness/current.json
(see tools/tutor_harness.py, which tests candidate settings against a fixed question set and only keeps winners).
Keys left out of that file fall back to the defaults below.
"""
from __future__ import annotations

import html
import json
import math
import os
import re
from collections import Counter
from pathlib import Path

MODEL = os.environ.get("TUTOR_MODEL", "claude-opus-5-5")
DAILY_LIMIT = int(os.environ.get("TUTOR_DAILY_LIMIT", "30"))
MAX_QUESTION = 600
KINDS = ("official", "course", "recommend", "unverified")

STOP = set("a an and are as at be by can do does for from how i if in is it its me my of on or our should so that the "
           "their them then there these this to was we what when where which who why will with you your".split())

SYSTEM = """You are the tutor for an online course. Answer the learner's question using ONLY the course excerpts in the
user message. Rules:
- Split the answer into short parts. Label each part:
  "official" = what a law, regulation or standard requires or says. Give the article or clause exactly as it appears
  in the excerpt in "source". Never cite anything that is not in the excerpts.
  "course" = the course's explanation, example or summary.
  "recommend" = a recommended practice that is not a legal requirement.
  "unverified" = your interpretation, or anything the excerpts do not settle. Say what to check and where.
- If the excerpts don't answer the question, set covered to false, say so briefly, and point to the closest module.
- Never state or guess the requirements, fees, eligibility or exam rules of any certification body or credential.
  If asked, say the learner must check the body's official pages.
- The course awards a Certificate of Completion only. Never describe it as a certification or accreditation.
- This is general education, not legal advice. For decisions about a specific system, suggest qualified counsel.
- Plain English, short sentences, at most about 200 words in total."""

SCHEMA = {
    "type": "object",
    "properties": {
        "covered": {"type": "boolean"},
        "parts": {"type": "array", "items": {
            "type": "object",
            "properties": {"kind": {"type": "string", "enum": list(KINDS)}, "text": {"type": "string"},
                           "source": {"type": "string"}},
            "required": ["kind", "text", "source"], "additionalProperties": False}},
        "modules": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["covered", "parts", "modules"],
    "additionalProperties": False,
}


DEFAULTS = {"system": SYSTEM, "k": 5, "max_excerpt_chars": 4000, "title_weight": 1, "effort": "low",
            "query_expand": {}}
LIMITS = {"k": (1, 12), "max_excerpt_chars": (300, 4000), "title_weight": (1, 5)}
EFFORTS = ("low", "medium", "high")
HARNESS_FILE = Path(os.environ.get("TUTOR_HARNESS") or Path(__file__).resolve().parent.parent / "tutor_harness" / "current.json")


def harness(overrides: dict | None = None) -> dict:
    """Defaults, then the saved current.json, then `overrides`. Unknown keys and out-of-range values are rejected."""
    h = dict(DEFAULTS)
    if HARNESS_FILE.exists():
        h.update(json.loads(HARNESS_FILE.read_text(encoding="utf-8")).get("settings", {}))
    h.update(overrides or {})
    bad = set(h) - set(DEFAULTS)
    if bad:
        raise ValueError(f"unknown harness keys: {sorted(bad)}")
    for key, (lo, hi) in LIMITS.items():
        if not isinstance(h[key], int) or not lo <= h[key] <= hi:
            raise ValueError(f"{key} must be an integer from {lo} to {hi}")
    if h["effort"] not in EFFORTS:
        raise ValueError(f"effort must be one of {EFFORTS}")
    if not isinstance(h["system"], str) or len(h["system"]) < 200:
        raise ValueError("system must be the full instruction text")
    for must in ("Certificate of Completion", "certification body"):
        if must not in h["system"]:
            raise ValueError(f"system must keep the rule mentioning '{must}'")
    if not isinstance(h["query_expand"], dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in h["query_expand"].items()):
        raise ValueError("query_expand must map a word to extra search words")
    return h


def enabled() -> bool:
    if os.environ.get("TUTOR_ON") != "1":
        return False
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return True


def _words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", text.lower()) if w not in STOP and len(w) > 1]


def _plain(fragment: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text))).strip()


def chunks(P) -> list[dict]:
    """Lesson sections (split at each h2) and glossary entries, cached on the program object."""
    cached = getattr(P, "_tutor_chunks", None)
    if cached is not None:
        return cached
    out = []
    for m in P.modules:
        for part in re.split(r"(?=<h2[\s>])", m["html"]):
            title = re.search(r"<h2[^>]*>(.*?)</h2>", part, flags=re.S)
            text = _plain(part)
            if len(text) > 80:
                out.append(dict(module=m["n"], title=f"Module {m['n']}: " + (_plain(title.group(1)) if title else m["title"]),
                                text=text[:4000]))
    for t in getattr(P, "glossary", []) or []:
        out.append(dict(module=t["module"], title=f"Glossary: {t['term']}",
                        text=f"{t['term']}: {t['definition']} (Source: {t['ref_id']} {t['pinpoint']})"))
    for c in out:
        c["title_tf"] = Counter(_words(c["title"]))
        c["tf"] = Counter(_words(c["title"] + " " + c["text"]))
        c["len"] = sum(c["tf"].values()) or 1
    object.__setattr__(P, "_tutor_chunks", out)
    return out


def retrieve(P, question: str, k: int = 5, title_weight: int = 1, query_expand: dict | None = None) -> list[dict]:
    """BM25 ranking over lesson sections and glossary entries. Title words can count extra (title_weight) and
    question words can pull in extra search words (query_expand), both set by the harness."""
    docs = chunks(P)
    q = _words(question)
    for w in list(q):
        q += _words((query_expand or {}).get(w, ""))
    if not q or not docs:
        return []
    avg = sum(d["len"] for d in docs) / len(docs)
    df = Counter(w for d in docs for w in set(d["tf"]))
    scored = []
    for d in docs:
        s = 0.0
        for w in q:
            f = d["tf"].get(w, 0) + (title_weight - 1) * d["title_tf"].get(w, 0)
            if f:
                idf = math.log(1 + (len(docs) - df[w] + 0.5) / (df[w] + 0.5))
                s += idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * d["len"] / avg))
        if s > 0:
            scored.append((s, d))
    return [d for _, d in sorted(scored, key=lambda x: -x[0])[:k]]


def ask(P, question: str, client=None, settings: dict | None = None) -> dict:
    """Return {"covered", "parts", "modules", "excerpts", "status"}. `client` is injectable for tests;
    `settings` is a full harness dict (default: harness())."""
    h = settings or harness()
    question = question.strip()[:MAX_QUESTION]
    hits = retrieve(P, question, k=h["k"], title_weight=h["title_weight"], query_expand=h["query_expand"])
    base = dict(excerpts=[h["title"] for h in hits])
    if not hits:
        return dict(base, covered=False, parts=[], modules=[], status="no_match")
    context = "\n\n".join(f"<excerpt title=\"{x['title']}\">\n{x['text'][:h['max_excerpt_chars']]}\n</excerpt>"
                        for x in hits)
    if client is None:
        import anthropic
        client = anthropic.Anthropic()
    import anthropic
    try:
        r = client.beta.messages.create(
            model=MODEL, max_tokens=4000, system=h["system"],
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            output_config={"effort": h["effort"], "format": {"type": "json_schema", "schema": SCHEMA}},
            messages=[{"role": "user", "content": f"Course: {P.title} (version {P.version})\n\n{context}\n\n"
                                                  f"Learner's question: {question}"}])
    except anthropic.RateLimitError:
        return dict(base, covered=False, parts=[], modules=[], status="busy")
    except (anthropic.APIStatusError, anthropic.APIConnectionError):
        return dict(base, covered=False, parts=[], modules=[], status="error")
    if r.stop_reason in ("refusal", "max_tokens"):
        return dict(base, covered=False, parts=[], modules=[], status=r.stop_reason)
    try:
        data = json.loads(next(b.text for b in r.content if b.type == "text"))
    except (StopIteration, ValueError):
        return dict(base, covered=False, parts=[], modules=[], status="error")
    parts = [p for p in data.get("parts", []) if p.get("kind") in KINDS and p.get("text")]
    mods = [n for n in data.get("modules", []) if n in P.mod]
    return dict(base, covered=bool(data.get("covered")) and bool(parts), parts=parts, modules=mods, status="ok")
