# 22 — Automation Runbook

**Version:** 1.0 · **Effective:** 2026-12-03

| Task | How | Who |
|---|---|---|
| Build a course | program folder + lessons + bank; `python3 tools/add_items.py` | AI |
| Prepare BICSI application pack | export the agenda (module minutes from the platform's computed study time, minus quiz time), sample certificate PDF, lesson files | AI |
| Submit application and pay | BICSI portal | **Owner** |
| Enter Event ID after approval | `program.json` → `bicsi_event_id`; bump version; lock content | AI |
| Expiry watch | 2 years after approval: re-review or remove claims | AI reminds, owner decides |
