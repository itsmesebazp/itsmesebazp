# 22 — Automation Runbook

**Version:** 1.0 · **Effective:** 2026-12-03 · Platform-wide operations are in `PLATFORM/DEPLOY.md` and business 01's runbook. This file covers program-specific tasks only.

| Task | Command / action | Who |
|---|---|---|
| Add items | `python3 01_DPCERT_RESPONSIBLE_AI/tools/add_items.py` pattern, pointed at this folder's `data/items/*.py` (copy the tool when the bank is started) | AI |
| Patch items after SME review | `tools/patch_items.py` pattern | AI |
| Rebuild site | `python3 PLATFORM/site/build.py` | AI |
| Run tests | `cd PLATFORM && python3 -m pytest -q` | AI |
| Quarterly AMPP re-check | Re-read A01, A02, A05, A06 URLs; update 21_ | AI, owner reviews |
| Send AMPP inquiry | 04_ §5 | **Owner only** |
| Hire SME | 05_ §2 | **Owner only** |
