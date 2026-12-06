# ANAB readiness pack: certificate program accreditation (ASTM E2659)

**Status:** prepared 2026-12-06 by AI, ahead of ANAB's quote (owner sends the request; see CLAUDE.md open threads). Nothing submitted. Applying is an owner action (form FA 7304 plus documents; S60).
**Scope proposed (owner decision 2026-12-04):** all our own tiers. Level 1 *AI Literacy for Teams* and Level 2 *Running AI Governance* are built; Level 3 *AI Governance Exam Readiness* is not built. Level 4 is PECB's and cannot be ours.
**Caution:** the requirement headings below are our working summary of what an E2659 certificate program must show. We do **not** hold a copy of ASTM E2659-24 (paid standard). **UNVERIFIED** until checked against the purchased standard and ANAB's accreditation rules; buying the standard (about USD 50–100, UNVERIFIED) is an owner payment.

## 1. Evidence we already have, by requirement area
| Requirement area (working summary) | Level 2 Running AI Governance | Level 1 AI Literacy for Teams | Where |
|---|---|---|---|
| Needs analysis: who the course is for and why | Market and buyer research; rule deadlines | HR-team needs; state rules (IL, CA, CO, NYC) | `02_MARKET_RESEARCH.md`, `LEVEL1_AI_LITERACY_OUTLINE.md`, `PROSPECTS.md` |
| Purpose, scope and intended audience, published | `summary`, `audience` in program.json; course page | same | `course/program.json`, `level1/course/program.json` |
| Learning outcomes, documented | 8 modules, 29 objectives (LO1.x–LO8.x) | 4 modules, 16 objectives (LO1.x–LO4.x) | `07_CURRICULUM.md`, lesson objective boxes |
| Instruction aligned to outcomes | 8 lessons with exercises, scenarios, citations | 4 lessons, 2 worksheets | `site/lessons/`, `level1/site/lessons/` |
| Assessment aligned to outcomes | 252 items; every objective has 6–15 items | 64 items; every objective has 2–6 items | `data/question_bank.json`, `level1/data/question_bank.json` |
| Pass standard and its rationale | 75% on 10-item module quizzes and a 20-item final | 75% on 8-item module quizzes and a 20-item final | QA-05 in `18_QUALITY_ASSURANCE.md` |
| Item quality | Distractor explanations; balanced answer keys | Every wrong option explained; letters balanced A–D; no longest-answer cue | bank files; Level 1 quality pass (decision log 2026-12-06) |
| Certificate issued only after passing | Enforced by the platform | same | `PLATFORM/tools/pilot_e2e.py` (30/30, 2026-12-06) |
| Certificate content and verification | ID, holder, course, version, date, course length, QR; signed; public verify page; altered records fail | same | `PLATFORM/app/certificates.py`, `/verify` |
| Records of completion and retention | Stored per learner; kept 2 years after access ends, certificate records kept to stay verifiable | same | decision log 2026-12-04; `PLATFORM/tools/backup_db.py` |
| Claims control | Certificate of Completion only; no "certified" wording (tested) | same | CLAUDE.md claims rule; report test |
| Complaints, appeals, error reports | "Report an error" on every lesson; help page | same | `15_CUSTOMER_SUPPORT.md`, `PLATFORM/app/templates/help.html` |
| Content currency and review | Source register, source watch, scheduled rule checks | same | `21_SOURCE_REGISTER.md`, `data/source_watch.json`, `20_CONTINUOUS_IMPROVEMENT.md` |
| Accessibility | Automated, keyboard and reflow checks; screen-reader pass open | same | `PLATFORM/ACCESSIBILITY.md` |

## 2. Gaps to close before applying
1. **Legal entity** (LLC): ANAB accredits an organisation. Owner.
2. **Subject-matter expert sign-off** on each course and item bank. Today the content is AI-written and source-checked, with no named expert review (owner decision 2026-12-03: no paid reviewers for now). Likely the biggest gap. Owner decides who.
3. **Pass-standard study:** the 75% mark is a policy choice. An accreditor will expect a documented method (for example a modified-Angoff panel or a pilot-data review). Needs pilot learners' results.
4. **Item statistics** from real attempts: difficulty and discrimination per item, retire weak items. The platform records attempts; the analysis runs after the pilot.
5. **Written policies** as standalone documents: complaints and appeals, records retention, impartiality and conflicts of interest, certificate revocation, program review cycle. The content exists across files; it needs to be put into one policy manual.
6. **Level 3** is not built; apply for Levels 1–2 first, or wait.
7. **Purchase and read ASTM E2659-24** and map this table to its clauses (owner payment).

## 3. Suggested order
LLC → buy the standard → confirm ANAB's fee quote → expert review of Level 1 (smallest) → pilot learners → pass-standard and item analysis → policy manual → apply for Level 1 (and Level 2 if ready).
