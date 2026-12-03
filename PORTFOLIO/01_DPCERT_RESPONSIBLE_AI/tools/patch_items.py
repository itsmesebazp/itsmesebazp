#!/usr/bin/env python3
"""Revise existing bank items by ID after a source check.

    python3 tools/patch_items.py data/items/patches/2026-12-03.py

The file defines PATCHES = {"GAA-P1-NNN": dict(...)} using the add_items keys (stem, opts, ans, why, no,
ref, pin, status). Only the keys given are changed. last_reviewed is set to today and the minor version
is bumped. If the stem changes, the old stem is also replaced in data/items/*.py so add_items.py keeps
recognising the item and never re-adds the old version.
"""
import json
import runpy
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "data" / "question_bank.json"
SUFFIX = " (Select all that apply.)"


def main(path):
    patches = runpy.run_path(path)["PATCHES"]
    bank = json.loads(BANK.read_text())
    by_id = {q["id"]: q for q in bank["items"]}
    sources = list((ROOT / "data" / "items").glob("m*.py"))
    for qid, p in patches.items():
        q = by_id[qid]
        if "stem" in p:
            old = q["stem"].replace(SUFFIX, "")
            new = p["stem"]
            for f in sources:
                t = f.read_text()
                if old in t:
                    f.write_text(t.replace(old, new.replace('"', '\\"')))
        if "opts" in p:
            q["options"] = dict(zip("ABCDEF", p["opts"]))
        if "ans" in p:
            q["correct"] = list(p["ans"])
        multi = len(q["correct"]) > 1
        if "stem" in p:
            q["stem"] = p["stem"] + (SUFFIX if multi and "apply" not in p["stem"] else "")
        if "o" in p:
            q["objective"] = p["o"]
        if "why" in p:
            q["explanation"] = p["why"]
        if "no" in p:
            q["distractor_explanations"] = p["no"]
        if "ref" in p:
            q["source"]["ref_id"] = p["ref"]
        if "pin" in p:
            q["source"]["pinpoint"] = p["pin"]
        if "status" in p:
            q["verification_status"] = p["status"]
        q["type"] = "multiple" if multi else ("single" if q["type"] == "multiple" else q["type"])
        q["last_reviewed"] = date.today().isoformat()
        major, minor = (q.get("version", "1.0").split(".") + ["0"])[:2]
        q["version"] = f"{major}.{int(minor) + 1}"
        q["sme_approved"] = False
    BANK.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n")
    print(f"patched {len(patches)} items")


if __name__ == "__main__":
    main(sys.argv[1])
