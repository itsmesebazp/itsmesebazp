# 01 — Business Overview & Executive Summary

**Opportunity:** 01 — DPCert Responsible AI & Data Protection Training
**Version:** 1.0 · **Effective:** 2026-12-02 · **Status:** Autonomy Level 1 (Research) complete; Level 2 (Build) assets started
**Decision:** see §6 and `19_LAUNCH_CHECKLIST.md` → **DPCert pathway: HOLD. Pivoted business: CONDITIONAL GO.**

## 0. Owner decisions (v1.1, 2026-12-03). These override anything below that conflicts.
| Decision | Effect |
|---|---|
| **All courses fully online, self-paced** | Live clinics removed. P1 is 8 lessons + 8 auto-graded module quizzes + a 20-question final. |
| **No human grader** | All assessment is automatic (multiple choice, multiple response, calculation). Artefact rubrics are dropped from the pass requirement. Templates remain as downloads. |
| **Company buys access; each learner gets their own certificate automatically** | Gates: active seat + confirmed sign-in + 8/8 modules + final ≥ 75% (`tools/certificate_service.py`). Certificate text says "Certificate of Completion" with the non-accreditation statement (see §0a). |
| **Lean operation** | Owner + AI do the work; no paid reviewers or contractors. Cash cost about USD 120 to start and about USD 20/month (`python3 tools/financial_model.py --lean`). |
| **Merge #1, #6 (ISO AI Governance) and #18 (IAPP Privacy & AI Governance)** | One business: AI governance and privacy training. Folders 06 and 18 will not be built separately. |
| **IAPP considered instead of DPCert** | See `04_` §3 and `IAPP_APPLICATION_ANSWERS.md`. |

**Working prototype:** `site/course.html` (built by `python3 site/build.py`), published privately at https://claude.ai/artifact/A4U3B1ozpuZTf2TAQHNyXG

### 0a. Why the certificate says "Certificate", not "Certification"
Learners still get a certificate. The word "certification" usually signals an independently accredited credential (e.g. ISO/IEC 17024). Using it for an unaccredited course invites deceptive-advertising complaints (FTC Act §5) and makes corporate buyers distrust the product. "Certificate in AI Governance Practice" is the industry-standard term. It can become an accredited certificate (ASTM E2659) later.

### 0b. Risk the owner has accepted
No independent expert reviews the content before launch. Mitigation without cost: every rule cites its article or clause, secondary-source items are flagged "verify", and a public "report an error" link is planned.

## 1. The headline finding

The handoff assumes DPCert is a credential owner with a training-partner programme. **That could not be verified.** The only public trace of DPCert is one self-reported LinkedIn mention of a "Responsible AI Foundation (RAIF) Certification from DPCert" [S01]. I found no official website, legal entity, accreditation, exam specification, fee schedule or partner programme [S02]. The name also collides with unrelated PKI documents and a California Medi-Cal form [S03]. "Responsible AI Foundation" is used by at least two other unrelated organisations [S04].

Under the handoff's own rule (§19), an opportunity that fails the gate **"Is there a verified authorization pathway?"** must be marked HOLD. So **the DPCert-authorised-provider model is HOLD** until DPCert is identified and supplies its scheme documents.

The *market* behind the opportunity is real and verifiable: responsible-AI governance and AI-era data-protection training. Regulation is creating demand: the EU AI Act [S10, S11], Colorado's rewritten AI Act effective 1 Jan 2027 [S19], NYC LL 144 [S20], GDPR [S14] and India's DPDP rules [S22]. Hiring data points the same way [S37–S40]. Verified credential pathways also exist that **do not depend on DPCert** [S30, S32, S33].

The package is therefore built as a **DPCert-independent business** that can add DPCert as a channel later if it checks out.

## 2. The business (pivoted)

**Brand (owner decision 2026-12-03):** sold as the **AI Governance Practitioner** program of **Equality Consultation** (umbrella brand for every program; domain equalityconsultation.com, not yet registered). Earlier working name: Governed AI Academy. Trademark search still required, see `17_LEGAL_AND_COMPLIANCE.md` L-03.

**What it sells:** practical training that teaches compliance, privacy and product teams how to *operate* an AI governance programme, using the EU AI Act, NIST AI RMF, ISO/IEC 42001, GDPR and US state law.

| Product line | Credential issued | Authority needed | Phase |
|---|---|---|---|
| **P1. AI Governance Practitioner** (Level 2, built: about 8 h self-paced, no live sessions) | Company-issued **Certificate of Completion** (not a professional certification) | None. Lawful to issue now. | Launch |
| **P2. AI Literacy for Teams** (Level 1, 90 min, role-based tracks) | Company Certificate of Completion plus an employer-facing **AI literacy records report** that supports EU AI Act Art. 4 measures [S11] | None | Launch |
| **P3. AIGP Exam Readiness** (Level 3, practice bank + study plan) | Completion only. **IAPP awards AIGP**; we are an independent prep provider and say "not affiliated with IAPP". | None, but trademark care [S53] | Launch +3 mo |
| **P4. ISO/IEC 42001 Lead Implementer / Lead Auditor** | **PECB awards** the certification; we deliver as a PECB partner | PECB partnership + PECB-certified trainer [S33] | +6–9 mo |
| **P5. Responsible AI Foundation (DPCert)** | DPCert awards (if real) | DPCert partner agreement | **HOLD** |
| **P6. Own accredited certificate programme** | ASTM E2659 accredited certificate (ANAB) | ANAB accreditation (Opportunity #22) | Year 2+ |

## 3. Best initial target market

**Targets (owner, 2026-12-04): mid-market and large companies buying multiple seats.** Original beachhead: *mid-market B2B SaaS and fintech or HR-tech companies (100–2,000 employees) that sell AI-enabled products into the EU or into US consequential-decision use cases (hiring, lending, insurance, housing).*

Why this segment:
1. **A legal trigger with a date.** Colorado SB 26-189 applies from 1 Jan 2027 to ADMT in consequential decisions [S19]. The AI Act literacy measures already apply [S10, S11]. NYC LL 144 covers hiring tools [S20].
2. **A named buyer with a budget line.** The Head of Privacy, GC or Compliance usually owns it. These companies already buy privacy training and SOC 2 / ISO 27001 audits.
3. **Underserved middle.** Big Four and law firms serve enterprises. Udemy and free courses serve individuals [S36, S43]. Nobody sells a mid-market *team* package that combines practitioner training for the 2–10 people running governance with literacy seats for everyone else and audit-ready records.
4. **Expansion path.** Practitioner seats lead to literacy seats, then 42001 implementer training (P4), then annual refresh.

**Secondary:** individual privacy and compliance professionals moving into AI governance who buy P1 and P3 themselves (AIGP fee alone is USD 649–799 [S30], so they spend real money).

## 4. Five defensible advantages (detail in `03_COMPETITOR_INTELLIGENCE.md`)
1. **Obligation-to-task mapping:** every lesson ends in a working artefact (AI inventory, risk-tier decision record, FRIA/DPIA template, vendor questionnaire) the learner's company keeps.
2. **Multi-jurisdiction crosswalk** (AI Act × NIST AI RMF × ISO 42001 × GDPR × Colorado), version-controlled with dated sources. Competitors usually teach a single framework.
3. **Employer evidence pack:** completion and literacy records exportable for audits and AI Act Art. 4 documentation.
4. **Change-tracked currency:** visible "law changed → lesson updated" log. The Omnibus and Colorado rewrite show that content goes stale in months.
5. **Mid-market team pricing** with transparent per-seat rates. Many corporate competitors publish no team prices (UNVERIFIED pattern from S36).

## 5. Economics in one line
From `16_FINANCIAL_MODEL.md` (generated by `tools/financial_model.py`, founder salary excluded):

* **Realistic:** startup about USD 53k; peak cash need about USD 82k; first profitable month 7; cumulative break-even month 17; year-2 revenue about USD 350k.
* **Conservative:** never reaches cumulative break-even within 24 months and needs about USD 129k. This is why the plan starts with a validation sprint, not a full build.

Every demand input is an **assumption** awaiting validation through the pre-sale tests in `19_LAUNCH_CHECKLIST.md`.

## 6. Go / no-go summary

| Gate (handoff §19) | DPCert model | Pivoted model |
|---|---|---|
| Real customer? | Unknown | **Yes**: regulatory trigger and hiring evidence [S19, S37–S40]; purchase intent still to be validated |
| Verified authorization pathway? | **No** [S02] | **Yes** for P1–P3 (none needed); P4 via PECB [S33] |
| Legally able to provide service? | Unknown | Yes, with claims discipline (`17_`) |
| Qualified instructors hireable? | Unknown | Yes (AIGP / CIPP holders; PECB certifies trainers at no fee [S33]) |
| Profitable price? | Unknown | Modelled yes; unvalidated |
| CAC within budget? | Unknown | Unvalidated. This is the biggest risk. |

**Score:** 6.5 / 10 for the pivoted model (breakdown in `19_LAUNCH_CHECKLIST.md`).
**Recommendation:** proceed to a **USD ~15k, 90-day validation sprint** (pre-sell P1 to 10 companies, collect deposits) before spending the full launch budget. Contact DPCert in parallel.
