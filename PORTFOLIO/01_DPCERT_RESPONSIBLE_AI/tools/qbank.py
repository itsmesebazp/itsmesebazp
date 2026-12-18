#!/usr/bin/env python3
"""Question-bank engine: validate, coverage report, randomized practice tests, scoring
with weakness analysis and a personalised study plan.

    python3 tools/qbank.py validate
    python3 tools/qbank.py coverage
    python3 tools/qbank.py practice --n 10 --seed 7            # prints a test (no answers)
    python3 tools/qbank.py score answers.json                  # {"GAA-P1-001": ["B"], ...}

Policy: only items with sme_approved == true may be served to paying learners
(`--approved-only`). Practice results never predict or guarantee an official exam outcome.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "data" / "question_bank.json"
REQUIRED = ["id", "category", "difficulty", "objective", "type", "stem", "options", "correct",
            "explanation", "distractor_explanations", "source", "verification_status",
            "last_reviewed", "version", "sme_approved"]
TYPES = {"single", "multiple", "calculation", "scenario"}
CURRICULUM_LOS = ["LO1.1", "LO1.2", "LO1.3", "LO2.1", "LO2.2", "LO2.3", "LO3.1", "LO3.2", "LO3.3", "LO3.4",
                  "LO3.5", "LO4.1", "LO4.2", "LO4.3", "LO4.4", "LO5.1", "LO5.2", "LO5.3", "LO5.4", "LO6.1",
                  "LO6.2", "LO6.3", "LO7.1", "LO7.2", "LO7.3", "LO8.1", "LO8.2", "LO8.3", "LO8.4"]
PASS_MARK = 0.75
DISCLAIMER = ("Practice results are for study planning only. They do not predict or guarantee "
              "the result of any official examination.")


def load(path: Path = BANK) -> list[dict]:
    return json.loads(path.read_text())["items"]


def validate(items: list[dict]) -> list[str]:
    errors, seen = [], set()
    for it in items:
        iid = it.get("id", "<no id>")
        for k in REQUIRED:
            if k not in it:
                errors.append(f"{iid}: missing {k}")
        if iid in seen:
            errors.append(f"{iid}: duplicate id")
        seen.add(iid)
        if it.get("type") not in TYPES:
            errors.append(f"{iid}: bad type {it.get('type')}")
        opts = it.get("options", {})
        correct = it.get("correct", [])
        if not correct or any(c not in opts for c in correct):
            errors.append(f"{iid}: correct answer not among options")
        if it.get("type") in {"single", "calculation"} and len(correct) != 1:
            errors.append(f"{iid}: single-answer item must have exactly one key")
        if it.get("type") == "multiple" and len(correct) < 2:
            errors.append(f"{iid}: multiple-response item should have >=2 keys")
        wrong = set(opts) - set(correct)
        missing = wrong - set(it.get("distractor_explanations", {}))
        if missing:
            errors.append(f"{iid}: no distractor explanation for {sorted(missing)}")
        if not it.get("source", {}).get("ref_id") or not it.get("source", {}).get("pinpoint"):
            errors.append(f"{iid}: source ref_id + pinpoint required")
        if it.get("difficulty") not in (1, 2, 3):
            errors.append(f"{iid}: difficulty must be 1-3")
        if it.get("objective") not in CURRICULUM_LOS:
            errors.append(f"{iid}: objective {it.get('objective')} not in curriculum")
    return errors


def coverage(items: list[dict], target: int = 6) -> dict[str, int]:
    counts = defaultdict(int)
    for it in items:
        counts[it["objective"]] += 1
    return {lo: counts.get(lo, 0) for lo in CURRICULUM_LOS}


def practice_test(items: list[dict], n: int, seed: int | None = None, approved_only: bool = False,
                  focus: list[str] | None = None) -> list[dict]:
    pool = [i for i in items if (i["sme_approved"] or not approved_only)]
    if focus:
        focused = [i for i in pool if i["objective"] in focus or i["category"] in focus]
        pool = focused or pool
    rng = random.Random(seed)
    chosen = rng.sample(pool, min(n, len(pool)))
    chosen.sort(key=lambda i: i["difficulty"])  # difficulty progression
    out = []
    for it in chosen:
        keys = list(it["options"])
        rng.shuffle(keys)
        out.append({"id": it["id"], "stem": it["stem"], "type": it["type"],
                    "options": {k: it["options"][k] for k in keys}})
    return out


def score(items: list[dict], answers: dict[str, list[str]]) -> dict:
    by_id = {i["id"]: i for i in items}
    per_obj = defaultdict(lambda: [0, 0])
    feedback = []
    correct_total = 0
    for qid, given in answers.items():
        it = by_id.get(qid)
        if not it:
            continue
        ok = sorted(given) == sorted(it["correct"])
        correct_total += ok
        per_obj[it["objective"]][0] += ok
        per_obj[it["objective"]][1] += 1
        if not ok:
            wrong = [g for g in given if g not in it["correct"]]
            feedback.append({"id": qid, "your_answer": given, "correct": it["correct"],
                             "explanation": it["explanation"],
                             "why_not": {w: it["distractor_explanations"].get(w, "") for w in wrong},
                             "source": it["source"]})
    total = len([a for a in answers if a in by_id])
    pct = correct_total / total if total else 0.0
    weak = sorted([lo for lo, (c, t) in per_obj.items() if t and c / t < PASS_MARK],
                  key=lambda lo: per_obj[lo][0] / per_obj[lo][1])
    plan = [f"Review lesson for {lo}, then take a focused 5-item set on {lo}" for lo in weak]
    return {"score_pct": round(100 * pct, 1), "correct": correct_total, "total": total,
            "practice_threshold_met": pct >= PASS_MARK, "weak_objectives": weak,
            "study_plan": plan or ["No weak objectives. Take a timed full simulation."],
            "retake_recommendation": "retake after study plan" if weak else "proceed to timed simulation",
            "feedback": feedback, "disclaimer": DISCLAIMER}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("coverage")
    p = sub.add_parser("practice")
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--seed", type=int)
    p.add_argument("--approved-only", action="store_true")
    s = sub.add_parser("score")
    s.add_argument("answers")
    a = ap.parse_args(argv)
    items = load()
    if a.cmd == "validate":
        errs = validate(items)
        print("\n".join(errs) if errs else f"OK: {len(items)} items valid")
        return 1 if errs else 0
    if a.cmd == "coverage":
        cov = coverage(items)
        for lo, c in cov.items():
            flag = "  <-- below 3" if c < 3 else ""
            print(f"{lo:6} {c:3}{flag}")
        print(f"\nLOs with 0 items: {sum(1 for c in cov.values() if c == 0)} / {len(cov)}; target is >=6 per LO before launch")
        return 0
    if a.cmd == "practice":
        print(json.dumps(practice_test(items, a.n, a.seed, a.approved_only), indent=2))
        return 0
    if a.cmd == "score":
        print(json.dumps(score(items, json.loads(Path(a.answers).read_text())), indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
