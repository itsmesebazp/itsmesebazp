# 08 — Learning Materials

**Version:** 1.0-draft · **Status:** sample lesson written; **not SME-approved, not publishable** (QA-02)

## 1. Production standard (every lesson)
1. Objective statement (LO id) → 2. Why it matters (workplace hook) → 3. Explanation in original words with citation tags `[R-…, pinpoint]` → 4. Diagram → 5. Worked scenario → 6. Common mistakes → 7. Knowledge check (from `data/question_bank.json`) → 8. Artefact step → 9. "What's official vs our advice" box.
Accessibility: WCAG 2.2 AA [S54]; captions and transcripts for all video; alt text for diagrams; reading level target grade 10–12.

## 2. Sample lesson — M3 L2: "Is it prohibited? Screening against Article 5"
**LO3.2** · 15 min · Sources: R-EU-AIA Art. 5 (as originally adopted; check Omnibus amendments [S11, S12])

**Why it matters.** Prohibited practices carry the AI Act's highest fines: up to EUR 35m or 7% of worldwide turnover, whichever is higher, and the lower of the two for SMEs [R-EU-AIA Art. 99(3), 99(6)]. They have applied since 2 February 2025 [R-EU-AIA Art. 113(a); S10]. Screening for them is the first gate in your inventory triage, before you spend any effort on high-risk analysis.

**Explanation.** Article 5 is a list of *uses*, not technologies. The same face-analysis model might be fine for unlocking a phone and prohibited when used to infer an employee's emotions at work [Art. 5(1)(f)]. So screening asks "what is this system *used for*, on *whom*, in *what context*?". It does not ask "what kind of model is it?". The categories your triage should test include, in summary:
* manipulative or deceptive techniques, or exploitation of vulnerabilities, that materially distort behaviour and cause significant harm [Art. 5(1)(a)–(b)];
* social scoring leading to detrimental or unjustified treatment [Art. 5(1)(c)];
* predicting criminal offences based solely on profiling or personality traits [Art. 5(1)(d)];
* untargeted scraping of facial images to build facial-recognition databases [Art. 5(1)(e)];
* emotion recognition in workplaces and education, except for medical or safety reasons [Art. 5(1)(f)];
* biometric categorisation to infer sensitive characteristics such as race, political opinions or sexual orientation [Art. 5(1)(g)];
* real-time remote biometric identification in public spaces for law enforcement, subject to narrow exceptions [Art. 5(1)(h)].

*SME check required: confirm each paraphrase and sub-paragraph letter against the consolidated text.*

**Diagram (text spec for designer):** a three-gate funnel. Gate 1 "Art. 5 prohibited?" → STOP / redesign. Gate 2 "Annex III or Annex I high-risk?" → high-risk track. Gate 3 "Art. 50 transparency case?" → notice track. Otherwise → minimal-risk register entry.

**Worked scenario.** *NorthPeak Logistics* (fictional) buys a driver-safety camera that flags drowsiness and, in a premium tier, "driver mood". Drowsiness detection for safety can fall within the medical/safety exception. "Mood" scoring used in performance reviews would be workplace emotion inference for a non-safety purpose. **Triage outcome:** disable the mood feature contractually and technically, and record the rationale in the inventory (artefact A1).

**Common mistakes.** (1) Treating vendor marketing ("sentiment insights") as harmless. (2) Assuming the vendor carries all responsibility, when deployers using a prohibited system are themselves exposed. (3) Not re-screening when a vendor ships new features.

**Official vs our advice.**
| Official requirement | Our recommended practice |
|---|---|
| Do not place on the market, put into service or use AI systems for the Art. 5 practices | Re-screen every inventory item on each vendor release; add an Art. 5 warranty to vendor contracts |

## 3. Study guide (P3) structure
Domain overview → key terms → "exam traps" (original) → 20-item drill → links to free primary sources (EUR-Lex, NIST). No reproduction of IAPP materials.

## 4. Glossary (seed, original definitions; cite on publication)
**As built (2026-12-04):** 43 terms in `data/glossary.json` (our wording, each with source and pinpoint, reviewed against the lessons; AI literacy reflects the amended Art. 4). Published at `/ai-governance/glossary` (public, for search) and inside the course. Update it with each content release (`20_`).

| Term | Definition (our words) | Source |
|---|---|---|
| Provider | Develops an AI system or GPAI model (or has it developed) and places it on the market or puts it into service under its own name or trademark | R-EU-AIA Art. 3(3) |
| Deployer | Uses an AI system under its authority, except for personal non-professional activity | R-EU-AIA Art. 3(4) |
| FRIA | Fundamental rights impact assessment required of certain deployers before using certain high-risk systems | R-EU-AIA Art. 27 |
| DPIA | Data protection impact assessment for processing likely to result in high risk | R-EU-GDPR Art. 35 |
| AIMS | AI management system per ISO/IEC 42001 | R-ISO-42001 |
| ADMT | Automated decision-making technology (Colorado 2026 framing) | R-CO-ADMT |
| Impact ratio | Selection (or scoring) rate of a category divided by that of the most-selected category | R-NYC-144 |
| Confabulation | GenAI output that is confidently stated but false | R-NIST-GAI |

## 5. Instructor materials (P1 live clinics)
Clinic 1 "Triage lab": facilitator runs 3 fictional inventories, learners classify in breakout rooms, then debrief against the answer rationale. Clinic 2 "Assessment review": peer review of artefact A2 with the rubric. Facilitator guide includes timing, a "don't give legal advice" script and escalation rules for learner-specific legal questions.

**As built (2026-12-04), study guide:** `/learn/<program>/study-guide` builds a printable study guide from the course itself: per module, the objectives, key ideas, section outline, glossary terms and the sources cited. Learners print it or save it as PDF from the browser; it always matches the current course version. Video is not built (not needed for an auto-graded text course; candidate only).
