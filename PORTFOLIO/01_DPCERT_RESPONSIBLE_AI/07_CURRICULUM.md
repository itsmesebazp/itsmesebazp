# 07 — Curriculum

**Version:** 1.0-draft · **Effective:** not yet published (requires SME approval, `18_` QA-02)

> **As-built status (2026-12-03, content v1.1-draft):** P1 is built as a self-paced online course with 8 written lessons (`site/lessons/m01–m08.html`, about 2,000–2,500 words each). Each has objectives, worked tables, a timed exercise with a CSV template, a workplace scenario and takeaways. The question bank has 252 original items covering all 29 learning objectives. Each module quiz draws 10 items at random, and the final draws 20, spread across the modules. Grading is automatic and the pass mark is 75%. The study time the site shows is computed from the lesson words, exercises and quiz items: about 8 hours. There are **no live clinics and no artefact grading** in the as-built version; the plan below differs on both points. **Every item is `sme_approved=false`** All `[[?]]` flags in the lessons were resolved on 2026-12-03 (see the source check below). Every objective now has at least 6 items.

### Source check, 2026-12-03

| Statement | Finding | Where updated |
|---|---|---|
| Digital Omnibus on AI | Reg. (EU) 2026/1744. Published in the OJ on 24 Jul 2026; in force 27 Jul 2026. Annex III high-risk applies from 2 Dec 2027 and Annex I from 2 Aug 2028. New Art. 5 prohibitions apply from 2 Dec 2026. Art. 50 still applies from 2 Aug 2026 (Art. 111(4) grace to 2 Dec 2026 for existing generative systems). | m01; items 057, 229 |
| AI Act Art. 4 | Replaced: "take measures to support the development of AI literacy"; "does not require ... any specific level of AI literacy of any individual". | m01, m07; items 020, 201, 204 |
| AI Act Art. 10(5) | Moved to a new Art. 4a and extended to deployers of high-risk systems and to other AI systems. It is a permission, not a duty. | m04; item 147 |
| Colorado | SB 24-205 never took effect. It was repealed and re-enacted by SB 26-189 (signed 14 May 2026; main duties from 1 Jan 2027). Scope is ADMT used in consequential decisions. Duties: notice, a 30-day adverse-decision explanation, correction and human review. Enforced by the AG only, with a 60-day cure period until 2030. Reports say impact assessments and risk management programmes were dropped (secondary source). | m01, m03, m08; items 023, 024, 118–120, 234, 235 + new |
| Texas TRAIGA | HB 149, effective 1 Jan 2026; enforced by the AG; includes a sandbox. | m01 |
| Illinois | HB 3773, effective 1 Jan 2026. Notice details are left to IDHR rules (final rules not confirmed). | m01 |
| California ADMT | Regulations approved Sep 2025. Risk-assessment duties from 1 Jan 2026; ADMT duties from 1 Jan 2027. | m01 |
| Canada AIDA | Died with Bill C-27 when Parliament was prorogued on 6 Jan 2025. The lesson had said "dissolved"; corrected. | m01 |
| Commission Art. 6 guidelines | Published in draft on 19 May 2026; final version not yet confirmed. | m03 |
| ISO/IEC 42005 | Published May 2025; a guidance standard. | m04 |
| CJEU C-203/22 | Dun & Bradstreet Austria (2025): the person must be told the procedure and principles actually applied; trade secrets are weighed by a court or authority. | m05 |
| MCC-AI | Updated Mar 2025; high-risk and "light" versions; non-binding. | m06 |
| NYC LL 144 penalties | Up to $500 for a first violation, then $500–$1,500; each day of use is a separate violation (§ 20-873). | m08 |

**Confidence:** every finding above rests on official bill or standards pages, a reproduction of the Official Journal text, or two or more independent professional summaries. Direct fetches of EUR-Lex, the NYC code library and the Colorado bill PDF failed. Re-confirm those three against the primary text, and have the SME sign off, before launch. Revised and new items are marked `VERIFIED-SECONDARY`; the rest remain `BACKGROUND`, and none is `sme_approved`.

## Level structure (each level exists for a distinct job)

| Level | Product | Audience | Why it exists | Hours |
|---|---|---|---|---|
| 1 Fundamentals | **P2 AI Literacy for Teams** | All staff using AI; role tracks: General, People Managers, HR/Recruiting, Engineering/Product, Customer-facing | Supports AI Act Art. 4 literacy measures [S11]; safe-use behaviours | 1.5 |
| 2 Applied | **P1 AI Governance Practitioner** | Privacy, compliance, legal, risk staff running the programme | Builds the programme: inventory → classify → assess → control → monitor | About 8 (as built, self-paced; no live sessions) |
| 3 Professional | **P3 AIGP Exam Readiness** | Individuals sitting IAPP AIGP | Exam-domain coverage, practice and diagnostics (independent, not IAPP-affiliated) | 20–30 self-study |
| 4 Specialist | **P4 ISO/IEC 42001 Lead Implementer (PECB)** | AIMS implementers | Recognised personnel certification via PECB | 5 days (PECB format) |

Level 3 is *not* a superset of Level 2. Level 2 is programme operation; Level 3 is breadth for a third-party exam blueprint. The AIGP Body of Knowledge must be mapped from IAPP's published BoK (**UNVERIFIED version**: download the current BoK from iapp.org before mapping; do not use third-party summaries).

---

## P1 — AI Governance Practitioner (Level 2)

**Description:** a hands-on course that takes a learner from "we use AI" to a documented, defensible AI governance programme across EU, US and international frameworks.
**Prerequisites:** working knowledge of data protection basics (GDPR or US privacy). Diagnostic pre-test offered.
**Pass standard:** final assessment ≥ 75% *and* submission of 3 artefacts meeting the rubric (SME or trained-reviewer graded).

### Programme learning outcomes (PLO)
| PLO | By the end, the learner can… | Assessed by |
|---|---|---|
| PLO1 | Determine an organisation's role (provider, deployer, importer, distributor) for a given AI system under the AI Act | MCQ + scenario |
| PLO2 | Classify AI systems by risk tier (prohibited, high-risk, transparency, minimal) and document the rationale | Scenario + artefact A1 |
| PLO3 | Run an integrated AI impact assessment that satisfies DPIA (GDPR Art. 35), FRIA (AI Act Art. 27) where applicable, and US ADMT expectations | Artefact A2 |
| PLO4 | Design human-oversight, transparency and monitoring controls mapped to NIST AI RMF and ISO/IEC 42001 | MCQ + artefact A3 |
| PLO5 | Build an AI literacy and competence programme with evidence records | MCQ |
| PLO6 | Govern third-party AI vendors (due diligence, contracts, monitoring) | Scenario |
| PLO7 | Maintain the programme as law changes (change-control, horizon scanning) | MCQ |

### Modules
| # | Module | Lesson objectives (LO) | Primary sources | Artefact |
|---|---|---|---|---|
| M1 | The AI governance landscape | LO1.1 distinguish binding law, voluntary frameworks and certifiable standards; LO1.2 explain the AI Act's risk-based structure; LO1.3 identify current application dates **from the consolidated text** | R-EU-AIA, R-EU-OMNI, R-NIST-RMF, R-ISO-42001, R-OECD | — |
| M2 | Roles & scope | LO2.1 apply Art. 3 definitions; LO2.2 spot when a deployer becomes a provider; LO2.3 territorial scope | R-EU-AIA Arts. 2, 3, 25 | Role memo |
| M3 | Inventory & classification | LO3.1 build an AI inventory; LO3.2 test against Art. 5 prohibitions; LO3.3 Annex III high-risk triage; LO3.4 Art. 50 transparency cases; LO3.5 Colorado "consequential decision" triage | R-EU-AIA Arts. 5, 6, 50, Annex III; R-CO-ADMT | **A1 Inventory + triage record** |
| M4 | Impact & risk assessment | LO4.1 DPIA vs FRIA vs AI impact assessment; LO4.2 NIST MAP/MEASURE; LO4.3 ISO 42001 risk and impact clauses (paraphrased); LO4.4 bias testing basics | R-EU-GDPR Art. 35; R-EU-AIA Art. 27; R-NIST-RMF; R-ISO-42001 Cl. 6; R-ISO-23894 | **A2 Integrated impact assessment** |
| M5 | Controls: oversight, transparency, data, security | LO5.1 Art. 14 and Art. 26 oversight design; LO5.2 notices (Art. 50, GDPR 13–15, LL 144); LO5.3 data governance Art. 10; LO5.4 GenAI risks (NIST AI 600-1) | R-EU-AIA, R-NIST-GAI, R-NYC-144 | **A3 Control set** |
| M6 | Vendors & contracts | LO6.1 due-diligence questionnaire; LO6.2 contract flow-downs; LO6.3 ongoing monitoring | R-EU-AIA Arts. 13, 25, 26 | Vendor questionnaire |
| M7 | People: literacy & competence | LO7.1 design role-based literacy; LO7.2 evidence records; LO7.3 ISO 42001 Cl. 7.2/7.3 competence and awareness | R-EU-AIA Art. 4 (amended); R-ISO-42001 Cl. 7 | Literacy plan |
| M8 | Run & improve | LO8.1 incidents and post-market monitoring (Arts. 72–73); LO8.2 internal audit (42001 Cl. 9); LO8.3 regulatory change control; LO8.4 penalties and enforcement landscape (Art. 99; Colorado AG cure period) | R-EU-AIA, R-ISO-42001 Cl. 9–10, R-CO-ADMT | Governance calendar |

Each module includes: about 90 min of lessons (video ≤ 8 min segments + reading), 1 workplace scenario, 1 knowledge check (8–12 items), an AI-tutor practice session, and a glossary slice.

### Curriculum ↔ assessment map
Generated from the question bank: `python3 tools/qbank.py coverage` prints items per LO and flags LOs with fewer than 3 items. Target: ≥ 6 items per LO before launch, ≥ 3 at difficulty ≥ 2.

---

## P2 — AI Literacy for Teams (Level 1)
Modules (15 min each): (1) What AI is and isn't; (2) Where AI goes wrong (hallucination, bias, data leakage); (3) Your organisation's AI policy (customer-supplied insert); (4) Data protection when using AI tools; (5) Prohibited and sensitive uses (Art. 5 awareness, hiring and credit contexts); (6) Role track module.
Assessment: 10-item check, 80% to complete. Record exported for employer.
Claims rule: the course may say *"designed to support your organisation's AI literacy measures under Article 4 of the EU AI Act"*. It may **not** say "makes you AI Act compliant".

## P3 — AIGP Exam Readiness (Level 3)
Structure follows the **current IAPP AIGP Body of Knowledge domains** (obtain from iapp.org; **UNVERIFIED** this session). Components: diagnostic test; domain lessons (original); 300+ original practice items (target); 2 timed simulations (100 items / 150 min, mirroring public format [S30]); weakness-based study plan.
Mandatory disclaimer: *"Independent preparation course. Not affiliated with, endorsed by or sponsored by the IAPP. AIGP is a trademark of the IAPP. Passing our practice exams does not guarantee a passing score."*

## P4 — ISO/IEC 42001 Lead Implementer
Delivered **only** with PECB official courseware once the partnership is signed. No curriculum is authored by us.

## Glossary (seed; full list in `08_LEARNING_MATERIALS.md`)
Provider · Deployer · High-risk AI system · General-purpose AI model · FRIA · DPIA · AIMS · ADMT · Consequential decision · Human oversight · Post-market monitoring · AI literacy.
