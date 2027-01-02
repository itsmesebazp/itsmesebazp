# 10 — Student Platform

**Version:** 1.0 · **Effective:** 2026-12-03

No new app. This business is a program on the shared Equality Consultation platform (`PORTFOLIO/PLATFORM`).

## Status 2026-12-03: added (Pilot)
Registered in `PLATFORM/programs.json`. The platform gained an optional `cert_statement` field in program.json, which is appended to the certificate statement (used here for hours/PDH wording and the AMPP non-affiliation statement). Content checks: `PLATFORM/tests/test_programs.py`.

## Steps used
1. Create `02_AMPP_CORROSION/course/program.json`: slug `coatings`, code `PCC`, title "Protective Coatings & Corrosion Practitioner", status `coming-soon` → `draft` → `live`, pass_mark 0.75, 10 quiz items, 20 final items, 8 module titles from 07_.
2. Add lessons in `site/lessons/`, worksheets in `site/worksheets/`, the bank in `data/question_bank.json`.
3. Add `{"content": "../02_AMPP_CORROSION"}` to `PLATFORM/programs.json`.
4. Run the platform tests; rebuild the static site (`python3 PLATFORM/site/build.py`).

Certificates: `EC-PCC-<year>-XXXXXX`, verified at `/verify/<id>`.

## One platform change needed
P2 modules are short and stand alone. Either (a) model each refresher as its own small program (1 module, 5-item quiz, no final), which works today if `final_items` is small; or (b) add a "credit hours" field to program.json and print it on the certificate (recommended, about half a day of work).
