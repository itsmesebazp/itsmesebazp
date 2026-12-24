#!/usr/bin/env python3
"""Append items written in compact form to data/question_bank.json.

    python3 tools/add_items.py data/items/m01.py

The file defines ITEMS = [dict(o=LO, cat=category, d=difficulty, stem=..., opts=[...], ans="B" or "AC",
why=explanation, no={"A": "...", ...}, ref=ref_id, pin=pinpoint, status="BACKGROUND"|"VERIFY")].
Items are matched by stem, so re-running the script never duplicates them. IDs continue the bank's sequence.
"""
import json
import runpy
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "data" / "question_bank.json"


def main(path):
    items = runpy.run_path(path)["ITEMS"]
    bank = json.loads(BANK.read_text())
    have = {q["stem"].replace(" (Select all that apply.)", "") for q in bank["items"]}
    nxt = max([int(q["id"].rsplit("-", 1)[1]) for q in bank["items"]] or [0]) + 1
    added = 0
    for it in items:
        if it["stem"].replace(" (Select all that apply.)", "") in have:
            continue
        keys = "ABCDEF"[: len(it["opts"])]
        correct = list(it["ans"])
        typ = it.get("t") or ("multiple" if len(correct) > 1 else "scenario" if len(it["stem"]) > 160 else "single")
        bank["items"].append({
            "id": f"PCC-P1-{nxt:03d}", "category": it["cat"], "difficulty": it["d"], "objective": it["o"], "type": typ,
            "stem": it["stem"] + (" (Select all that apply.)" if len(correct) > 1 and "apply" not in it["stem"] else ""),
            "options": dict(zip(keys, it["opts"])), "correct": correct, "explanation": it["why"],
            "distractor_explanations": {k: v for k, v in it["no"].items()},
            "source": {"ref_id": it["ref"], "pinpoint": it["pin"], "source_register": it.get("sr", "")},
            "verification_status": it.get("status", "BACKGROUND"), "last_reviewed": date.today().isoformat(),
            "version": "1.0", "sme_approved": False})
        nxt += 1
        added += 1
    BANK.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n")
    print(f"added {added}, bank now {len(bank['items'])}")


if __name__ == "__main__":
    main(sys.argv[1])
