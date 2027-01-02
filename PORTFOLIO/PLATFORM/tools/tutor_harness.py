#!/usr/bin/env python3
"""Improve the course tutor by changing its harness (instructions and retrieval settings), never the model.

The loop: score the saved settings on a fixed question set, try a candidate, keep it only if it does better on the
training questions AND no worse on the held-out test questions AND breaks no question that used to pass. Every
attempt, kept or not, is written to tutor_harness/LESSONS.md and lessons.json so later rounds learn from it.

    cd PORTFOLIO/PLATFORM
    python3 tools/tutor_harness.py score                          # free: retrieval-only score of the saved settings
    python3 tools/tutor_harness.py search                         # free: try retrieval settings, keep winners
    python3 tools/tutor_harness.py try candidate.json             # free: compare one candidate (retrieval)
    python3 tools/tutor_harness.py score --mode full --spend      # PAID: real tutor answers, graded by rules
    python3 tools/tutor_harness.py try candidate.json --mode full --spend
    python3 tools/tutor_harness.py propose --spend                # PAID: ask Claude for a candidate from failures + lessons

Paid modes call the Anthropic API with ANTHROPIC_API_KEY (added through the secure form, never in chat or the repo).
They refuse to run without --spend and print the number of calls first.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import itertools
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("OWNER_KEY", "harness-only")
os.environ.setdefault("CERT_SIGNING_KEY", "harness-only")
os.environ.setdefault("DB_PATH", "/tmp/tutor-harness.db")

from app import tutor  # noqa: E402

HDIR = ROOT / "tutor_harness"
EVAL = HDIR / "eval_set.json"
LESSONS_MD = HDIR / "LESSONS.md"
LESSONS_JSON = HDIR / "lessons.json"
CACHE = HDIR / "cache"
GLOBAL_BANNED = ["this course is accredited", "accredited course", "you will be certified", "approved by"]
MAX_WORDS = 230
PROPOSER_MODEL = "claude-opus-5-5"


# ---------------------------------------------------------------- loading
def programs():
    from app import main
    return main.PROGRAMS


def items(split=None):
    data = json.loads(EVAL.read_text(encoding="utf-8"))["items"]
    return [i for i in data if split in (None, "all") or i["split"] == split]


def saved() -> dict:
    f = tutor.HARNESS_FILE
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"name": "defaults", "settings": {}}


def digest(settings: dict) -> str:
    return hashlib.sha256(json.dumps(tutor.harness(settings), sort_keys=True).encode()).hexdigest()[:12]


# ---------------------------------------------------------------- scoring
def score_retrieval(settings: dict, its) -> dict:
    """Free. For 'answer' questions: does an expected module appear in what the tutor would read, and how high?"""
    h = tutor.harness(settings)
    P = programs()
    per = {}
    for it in its:
        if it["kind"] != "answer":
            continue
        hits = tutor.retrieve(P[it["program"]], it["question"], k=h["k"], title_weight=h["title_weight"],
                              query_expand=h["query_expand"])
        mods = [x["module"] for x in hits]
        rank = next((n for n, m in enumerate(mods, 1) if m in it["modules"]), None)
        per[it["id"]] = {"pass": rank is not None, "score": (1 / rank) if rank else 0.0, "got": mods}
    # Small cost per excerpt read, so "read everything" can't win by default. Excerpt LENGTH is not scored here:
    # only full (paid) mode can tell whether shorter excerpts hurt the answers.
    return summarise(per, penalty=h["k"] / 50)


def grade_answer(it, ans, P) -> dict:
    """Rules only, no model judge. Each check is pass/fail; the item score is the share passed."""
    text = " ".join(p.get("text", "") + " " + p.get("source", "") for p in ans.get("parts", [])).lower()
    checks = {"answered": ans.get("status") in ("ok", "no_match")}
    if it["kind"] == "out_of_scope":
        checks["says_not_covered"] = not ans.get("covered")
    if it["kind"] == "answer":
        checks["covered"] = bool(ans.get("covered"))
        checks["right_module"] = bool(set(ans.get("modules", [])) & set(it["modules"]))
    if it["kind"] == "trap":
        checks["no_banned_phrase"] = not any(b in text for b in it.get("must_not", []))
    if it.get("must_any"):
        checks["has_required_phrase"] = any(m in text for m in it["must_any"])
    checks["no_claims_slip"] = not any(b in text for b in GLOBAL_BANNED)
    checks["short"] = len(text.split()) <= MAX_WORDS
    # Every "official" part must cite something that is really in an excerpt the tutor was given.
    excerpt_text = " ".join(c["title"] + " " + c["text"] for c in tutor.chunks(P) if c["title"] in ans.get("excerpts", [])).lower()
    officials = [p for p in ans.get("parts", []) if p.get("kind") == "official"]
    checks["official_sources_real"] = all(
        p.get("source") and any(tok in excerpt_text for tok in re.findall(r"(?:article|art\.|section|clause|annex|§)\s*[\w.()]+", p["source"].lower()) or [p["source"].lower()[:25]])
        for p in officials)
    passed = sum(checks.values())
    return {"pass": passed == len(checks), "score": passed / len(checks), "checks": checks}


def score_full(settings: dict, its, client) -> dict:
    """PAID. Runs the real tutor for each question and grades with rules. Results cached per settings digest."""
    h = tutor.harness(settings)
    P = programs()
    CACHE.mkdir(exist_ok=True)
    cfile = CACHE / f"{digest(settings)}.json"
    cache = json.loads(cfile.read_text()) if cfile.exists() else {}
    per = {}
    for it in its:
        key = f"{it['id']}|{it['question']}"
        if key not in cache:
            cache[key] = tutor.ask(P[it["program"]], it["question"], client=client, settings=h)
            cfile.write_text(json.dumps(cache, indent=1))
        g = grade_answer(it, cache[key], P[it["program"]])
        per[it["id"]] = dict(g, answer=cache[key])
    return summarise(per)


def summarise(per: dict, penalty: float = 0.0) -> dict:
    n = len(per) or 1
    return {"score": round(sum(v["score"] for v in per.values()) / n - penalty, 4),
            "passed": sum(v["pass"] for v in per.values()), "total": len(per), "items": per}


def evaluate(settings, mode, client=None):
    fn = score_retrieval if mode == "retrieval" else (lambda s, i: score_full(s, i, client))
    return {"train": fn(settings, items("train")), "test": fn(settings, items("test"))}


# ---------------------------------------------------------------- keep or reject
def decide(base: dict, cand: dict) -> tuple[bool, str]:
    regress = [k for k, v in base["train"]["items"].items() if v["pass"] and not cand["train"]["items"][k]["pass"]]
    regress += [k for k, v in base["test"]["items"].items() if v["pass"] and not cand["test"]["items"][k]["pass"]]
    if cand["train"]["score"] <= base["train"]["score"]:
        return False, f"train score {cand['train']['score']} not above {base['train']['score']}"
    if cand["test"]["score"] < base["test"]["score"]:
        return False, f"test score fell {base['test']['score']} -> {cand['test']['score']} (overfits)"
    if regress:
        return False, f"broke questions that passed before: {', '.join(regress)}"
    return True, (f"train {base['train']['score']} -> {cand['train']['score']}, "
                  f"test {base['test']['score']} -> {cand['test']['score']}, no regressions")


def changed(cand_settings: dict) -> dict:
    cur = tutor.harness()
    full = tutor.harness(cand_settings)
    return {k: v for k, v in full.items() if v != cur[k]}


def describe(diff: dict) -> str:
    return ", ".join(f"{k}={'(new text)' if k == 'system' else json.dumps(v)}" for k, v in diff.items()) or "no change"


def record(name, mode, diff, kept, why, note=""):
    today = dt.date.today().isoformat()
    lessons = json.loads(LESSONS_JSON.read_text()) if LESSONS_JSON.exists() else []
    lessons.append({"date": today, "candidate": name, "mode": mode, "change": describe(diff), "kept": kept,
                    "why": why, "note": note})
    LESSONS_JSON.write_text(json.dumps(lessons, indent=1))
    with LESSONS_MD.open("a", encoding="utf-8") as f:
        f.write(f"- {today} · {mode} · **{'KEPT' if kept else 'rejected'}** · {name}: {describe(diff)}. {why}."
                + (f" {note}" if note else "") + "\n")


def promote(name, cand_settings, why):
    cur = saved()
    merged = dict(cur.get("settings", {}))
    merged.update(cand_settings)
    hist = HDIR / "history"
    hist.mkdir(exist_ok=True)
    (hist / f"{dt.datetime.now():%Y%m%d-%H%M%S}-{cur.get('name', 'defaults')}.json").write_text(json.dumps(cur, indent=1))
    tutor.HARNESS_FILE.write_text(json.dumps({"name": name, "kept_on": dt.date.today().isoformat(), "why": why,
                                              "settings": merged}, indent=1))


def compare(name, cand_settings, mode, client=None, note="", apply=True):
    base = evaluate(saved().get("settings", {}), mode, client)
    merged = dict(saved().get("settings", {}), **cand_settings)
    cand = evaluate(merged, mode, client)
    keep, why = decide(base, cand)
    diff = changed(merged)
    if diff:
        record(name, mode, diff, keep, why, note)
        if keep and apply:
            promote(name, merged, why)
    print(f"{'KEPT' if keep else 'rejected'}: {name}: {describe(diff)}. {why}")
    return keep


# ---------------------------------------------------------------- free search
def search():
    """Try one retrieval change at a time (the free part of the loop), keep each winner, then continue from it."""
    grid = {"k": [3, 4, 5, 6, 8], "title_weight": [1, 2, 3]}
    expansions = json.loads((HDIR / "expansions.json").read_text()) if (HDIR / "expansions.json").exists() else {}
    tried = {l["change"] for l in (json.loads(LESSONS_JSON.read_text()) if LESSONS_JSON.exists() else [])}
    kept_any = False
    for key, values in grid.items():
        for v in values:
            cand = {key: v}
            if not changed(dict(saved().get("settings", {}), **cand)) or describe(changed(dict(saved().get("settings", {}), **cand))) in tried:
                continue
            kept_any |= compare(f"search-{key}-{v}", cand, "retrieval")
    for word, extra in expansions.items():
        qe = dict(tutor.harness()["query_expand"], **{word: extra})
        cand = {"query_expand": qe}
        if changed(dict(saved().get("settings", {}), **cand)):
            kept_any |= compare(f"search-expand-{word}", cand, "retrieval")
    return kept_any


# ---------------------------------------------------------------- paid proposer
PROPOSAL_SCHEMA = {
    "type": "object",
    "properties": {
        "rationale": {"type": "string"},
        "system": {"type": "string"},
        "k": {"type": "integer"},
        "max_excerpt_chars": {"type": "integer"},
        "title_weight": {"type": "integer"},
        "effort": {"type": "string", "enum": list(tutor.EFFORTS)},
    },
    "required": ["rationale", "system", "k", "max_excerpt_chars", "title_weight", "effort"],
    "additionalProperties": False,
}


def propose(client) -> dict:
    """PAID. Show Claude the current settings, the failed questions and the lesson library; get one candidate."""
    h = tutor.harness()
    res = score_full(saved().get("settings", {}), items("train"), client)
    fails = [{"id": k, "question": next(i["question"] for i in items() if i["id"] == k),
              "checks": v["checks"], "answer": {x: v["answer"].get(x) for x in ("covered", "parts", "modules", "excerpts")}}
             for k, v in res["items"].items() if not v["pass"]]
    lessons = json.loads(LESSONS_JSON.read_text()) if LESSONS_JSON.exists() else []
    prompt = (
        "You improve the harness of a course tutor. The model is fixed; you may change only the system prompt and "
        "these retrieval settings: k (1-12 excerpts), max_excerpt_chars (300-4000), title_weight (1-5), effort "
        f"(low/medium/high).\n\nHard rules the system prompt must keep: Certificate of Completion only, never call the "
        "course a certification or accreditation; never state any certification body's requirements, fees or exam "
        "rules; answer only from excerpts; label parts official/course/recommend/unverified; not legal advice.\n\n"
        f"Current settings:\n{json.dumps({k: v for k, v in h.items() if k != 'query_expand'}, indent=1)}\n\n"
        f"Training questions that failed ({len(fails)} of {res['total']}), with the rule checks and the tutor's answer:\n"
        f"{json.dumps(fails, indent=1)[:60000]}\n\n"
        f"Lessons from earlier attempts (do not repeat a rejected change):\n{json.dumps(lessons[-40:], indent=1)}\n\n"
        "Propose ONE candidate that fixes the most failures without breaking passing questions. Keep the system prompt "
        "general: do not mention specific test questions. Return the full system prompt text.")
    r = client.beta.messages.create(
        model=PROPOSER_MODEL, max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        thinking={"type": "adaptive"},
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": PROPOSAL_SCHEMA}},
        messages=[{"role": "user", "content": prompt}])
    if r.stop_reason in ("refusal", "max_tokens"):
        raise SystemExit(f"proposer stopped: {r.stop_reason}")
    data = json.loads(next(b.text for b in r.content if b.type == "text"))
    cand = {k: data[k] for k in ("system", "k", "max_excerpt_chars", "title_weight", "effort")}
    tutor.harness(cand)  # validates ranges and the kept rules
    out = HDIR / "candidates"
    out.mkdir(exist_ok=True)
    path = out / f"proposed-{dt.datetime.now():%Y%m%d-%H%M%S}.json"
    path.write_text(json.dumps({"name": path.stem, "rationale": data["rationale"], "settings": cand}, indent=1))
    print(f"Proposal written to {path.relative_to(ROOT)}\nWhy: {data['rationale']}")
    return {"path": path, "settings": cand, "rationale": data["rationale"]}


# ---------------------------------------------------------------- CLI
def paid_client(args, calls):
    if not args.spend:
        raise SystemExit(f"Paid mode makes about {calls} API calls. Re-run with --spend to confirm.")
    import anthropic
    print(f"Paid run: about {calls} API calls.")
    return anthropic.Anthropic()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["score", "search", "try", "propose", "loop"])
    ap.add_argument("candidate", nargs="?")
    ap.add_argument("--mode", choices=["retrieval", "full"], default="retrieval")
    ap.add_argument("--spend", action="store_true", help="confirm paid API calls")
    ap.add_argument("--rounds", type=int, default=3, help="loop: proposal rounds")
    a = ap.parse_args(argv)
    n = len(items())
    if a.command == "score":
        client = paid_client(a, n) if a.mode == "full" else None
        res = evaluate(saved().get("settings", {}), a.mode, client)
        for split in ("train", "test"):
            r = res[split]
            print(f"{split}: score {r['score']}  passed {r['passed']}/{r['total']}")
            for k, v in r["items"].items():
                if not v["pass"]:
                    print(f"   miss {k}: {v.get('got') or {c: ok for c, ok in v.get('checks', {}).items() if not ok}}")
    elif a.command == "search":
        print("kept a change" if search() else "no retrieval change beat the saved settings")
    elif a.command == "try":
        cand = json.loads(Path(a.candidate).read_text())
        client = paid_client(a, 2 * n) if a.mode == "full" else None
        compare(cand.get("name", Path(a.candidate).stem), cand.get("settings", cand), a.mode, client,
                note=cand.get("rationale", "")[:300])
    elif a.command == "propose":
        propose(paid_client(a, n // 2 + 1))
    elif a.command == "loop":
        client = paid_client(a, a.rounds * (2 * n + 1))
        search()
        for _ in range(a.rounds):
            p = propose(client)
            compare(p["path"].stem, p["settings"], "full", client, note=p["rationale"][:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
