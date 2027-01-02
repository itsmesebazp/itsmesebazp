#!/usr/bin/env python3
"""Build site/course.html from the template, lesson modules and the question bank.

    python3 site/build.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

import sys
sys.path.insert(0, str(HERE))
from modules import MODULES  # noqa: E402

KEEP = ["id", "objective", "type", "stem", "options", "correct", "explanation",
        "distractor_explanations", "source", "verification_status"]
bank = [{k: q[k] for k in KEEP} for q in json.loads((ROOT / "data/question_bank.json").read_text())["items"]]
html = (HERE / "course_template.html").read_text()
html = html.replace("__BANK__", json.dumps(bank, ensure_ascii=False))
html = html.replace("__MODULES__", json.dumps(MODULES, ensure_ascii=False))
(HERE / "course.html").write_text(html)
print(f"wrote site/course.html ({len(html)//1024} KB, {len(bank)} questions, {len(MODULES)} modules)")
