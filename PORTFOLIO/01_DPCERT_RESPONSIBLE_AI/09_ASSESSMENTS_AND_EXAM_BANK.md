# 09 — Assessments & Exam Bank

**Version:** 1.0 · **Bank:** `data/question_bank.json` (33 original items, all `sme_approved: false`)
**Engine:** `tools/qbank.py` (validate · coverage · randomized practice · scoring + weakness analysis + study plan)

## 1. Item schema (all fields enforced by `qbank.py validate`)
`id · category · difficulty (1–3) · objective (LO) · type (single | multiple | calculation | scenario) · stem · options · correct · explanation · distractor_explanations (every wrong option) · source {ref_id, pinpoint, source_register} · verification_status · last_reviewed · version · sme_approved`

## 2. Current state (honest)
| Metric | Value | Launch target |
|---|---|---|
| Items | 33 | P1: ≥ 180 (6 × 29 LOs); P3: ≥ 300 |
| LOs with 0 items | 7 / 29 (LO1.2, LO3.1, LO4.3, LO5.3, LO6.1, LO6.3, LO8.3) | 0 |
| SME-approved items | 0 | 100% of served items |
| Items resting on secondary sources | 3 (Colorado, amended Art. 4) | Re-verified against primary text |
| Formats present | single, multiple-response, calculation | + scenario sets, artefact rubrics |

Rerun `python3 tools/qbank.py coverage` for the live figure.

## 3. Assessment design
| Product | Assessment | Pass standard | Notes |
|---|---|---|---|
| P1 | Module checks (formative); final 50-item exam drawn from the bank, stratified by LO; 3 artefacts graded on a rubric | ≥ 75% final **and** 3/3 artefacts pass | Pass mark to be set by modified-Angoff with 3+ SMEs before launch (QA-05) |
| P2 | 10-item check per role track | 80% | Unlimited retakes; records retained |
| P3 | Diagnostic (30 items); domain drills; 2 timed simulations (100 items / 150 min, matching the public AIGP format [S30]) | None (preparation) | "Does not guarantee a passing score" shown on every results page |
| P4 | PECB exam | PECB rules | We follow PECB exam-security requirements; no involvement in grading |

**Artefact rubric (A1 Inventory + triage):** completeness (all systems listed with owner and purpose) · correct role determination · Art. 5 screen recorded · Annex III/Art. 50 classification with rationale · source citations · next review date. Each criterion is scored 0–2; pass ≥ 9/12 with no zero on classification.

## 4. Analytics
**As built on the platform (2026-12-04):** module quizzes (10 items, 75%) and a 20-item final (75%), unlimited retakes with fresh draws; **practice sets** (10 or 20 items, by module, whole course or weak areas) and a **timed simulation** of the final (20 items, 30 minutes, auto-submits), both labelled "does not count" and "not a prediction of your final result"; a **free public diagnostic** (16 items, 2 per module, no sign-up, nothing stored). The 16 diagnostic items are listed in `course/program.json` → `diagnostic_items` and are **excluded** from quizzes, practice and the final, so public exposure never touches graded items. The P1 artefact rubric and the 24-hour final cool-down above are design targets, not built.
`qbank.score()` returns per-LO accuracy, weak objectives (< 75%), an ordered study plan and a retake recommendation. Production adds per-item p-value and point-biserial (flag p < 0.3 or > 0.95, rpb < 0.15) after 100 responses per item, for SME review (`18_` QA-06).

**As built:** every graded or practice answer is stored per item (`item_responses`). The learner's *My progress* page shows accuracy per topic (module × question category; rated after 3 answers), weak topics (< pass mark), an ordered study plan (re-read lessons, practise weak areas, then two timed simulations at the pass mark before the final) and retake advice after a failed final. Item statistics (p-value, point-biserial) for SME review can be computed from the same table once there are 100 responses per item.

## 5. Security & integrity
* No live exam content from IAPP, PECB, ISACA or DPCert. Writers sign a declaration. Items found to resemble live content are retired.
* P1 final: randomized forms, time limit, one attempt per 24 h, identity attestation; proctoring not required (completion certificate, not certification).
* AI tutor is disabled during the final exam.
