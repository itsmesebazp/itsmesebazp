"""Course tutor (handoff §10F): answers a learner's question from the course's own lessons and glossary only.

Off unless TUTOR_ON=1 and the Anthropic SDK has credentials (ANTHROPIC_API_KEY on the server, added through the
host's secret settings, never in the repo). Every answer is split into labelled parts so the learner can tell:
  official   what a law or standard says, with the article or clause from the course excerpt
  course     the course's own explanation
  recommend  a recommended practice (not a legal requirement)
  unverified an interpretation or anything the excerpts don't settle
The tutor never states certification or exam requirements of any credential body, and says so when asked.
"""
from __future__ import annotations

import html
import json
import math
import os
import re
from collections import Counter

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
        c["tf"] = Counter(_words(c["title"] + " " + c["text"]))
        c["len"] = sum(c["tf"].values()) or 1
    object.__setattr__(P, "_tutor_chunks", out)
    return out


def retrieve(P, question: str, k: int = 5) -> list[dict]:
    """BM25 ranking over lesson sections and glossary entries."""
    docs = chunks(P)
    q = _words(question)
    if not q or not docs:
        return []
    avg = sum(d["len"] for d in docs) / len(docs)
    df = Counter(w for d in docs for w in set(d["tf"]))
    scored = []
    for d in docs:
        s = 0.0
        for w in q:
            f = d["tf"].get(w, 0)
            if f:
                idf = math.log(1 + (len(docs) - df[w] + 0.5) / (df[w] + 0.5))
                s += idf * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * d["len"] / avg))
        if s > 0:
            scored.append((s, d))
    return [d for _, d in sorted(scored, key=lambda x: -x[0])[:k]]


def ask(P, question: str, client=None) -> dict:
    """Return {"covered", "parts", "modules", "excerpts", "status"}. `client` is injectable for tests."""
    question = question.strip()[:MAX_QUESTION]
    hits = retrieve(P, question)
    base = dict(excerpts=[h["title"] for h in hits])
    if not hits:
        return dict(base, covered=False, parts=[], modules=[], status="no_match")
    context = "\n\n".join(f"<excerpt title=\"{h['title']}\">\n{h['text']}\n</excerpt>" for h in hits)
    if client is None:
        import anthropic
        client = anthropic.Anthropic()
    import anthropic
    try:
        r = client.beta.messages.create(
            model=MODEL, max_tokens=4000, system=SYSTEM,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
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
