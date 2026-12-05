# 06 — Industry Knowledge Base (architecture + reference library)

**Version:** 1.0 · **Effective:** 2026-12-02 · **Next scheduled review:** 2027-01-05 (Colorado AG rules), then monthly

## 1. Architecture

```
knowledge_base/
  references/            one record per authoritative document (data/reference_library.json)
  claims/                atomic, citable statements, each tied to ref_id + pinpoint (article/clause/page)
  crosswalk/             obligation ↔ framework mappings (data/crosswalk.csv)
  lessons/               lesson text; every factual sentence carries a claim_id
  questions/             question bank (data/question_bank.json) referencing objective + source
```

Data rules:
* **Reference record:** id, title, issuer, official URL, version, publication date, effective dates, status (`current` | `amended` | `superseded` | `proposed`), access route (free / paid / licence), last_checked, checked_by.
* **Claim record:** claim_id, text (our own words), ref_id, pinpoint, verification status (per `21_`), confidence, review_date.
* **Retrieval rule for the AI tutor:** answers may only be grounded in `claims` with status `VERIFIED-PRIMARY` or SME-approved `BACKGROUND`. Anything else is labelled "unverified interpretation".
* **Copyright:** ISO/IEC standards are paid and copyrighted. We cite clause numbers and paraphrase concepts; we **never** reproduce clause text or Annex A control wording. EU and US legislation is public; quoting is allowed with attribution.

## 2. Reference library (v1)

| ref_id | Document | Issuer | Version / date | Status | Access | Source reg. |
|---|---|---|---|---|---|---|
| R-EU-AIA | Regulation (EU) 2024/1689 (AI Act) | EU | OJ 12.7.2024; amended by Digital Omnibus on AI (in force 27 Jul 2026) | **amended**: use the consolidated text | Free (EUR-Lex) | S10–S13 |
| R-EU-OMNI | Digital Omnibus on AI amending Reg. 2024/1689 | EU | Reg. (EU) 2026/1744: OJ 24 Jul 2026; in force 27 Jul 2026. Annex III high-risk from 2 Dec 2027; Annex I from 2 Aug 2028; new Art. 5 prohibitions from 2 Dec 2026; Art. 4 rewritten; Art. 10(5) moved to new Art. 4a (checked 2026-12-03 via a reproduction of the OJ text; EUR-Lex fetch failed, re-confirm there) | current | Free | S11 |
| R-EU-GDPR | Regulation (EU) 2016/679 | EU | 2016 | current | Free | S14 |
| R-NIST-RMF | AI Risk Management Framework 1.0 (NIST AI 100-1) | NIST | Jan 2023 | current | Free | S15 |
| R-NIST-GAI | Generative AI Profile (NIST AI 600-1) | NIST | Jul 2024 | current | Free | S16 |
| R-ISO-42001 | ISO/IEC 42001:2023 AI management system | ISO/IEC | Dec 2023 | current | **Paid** (iso.org / ANSI webstore) | S17 |
| R-ISO-23894 | ISO/IEC 23894:2023 AI risk management guidance | ISO/IEC | 2023 | current | Paid | S18 |
| R-ISO-42005 | ISO/IEC 42005 AI system impact assessment | ISO/IEC | Published 2025-05 (1st ed.); guidance, not certifiable (checked 2026-12-03, iso.org listing) | current | Paid | S18 |
| R-ISO-42006 | ISO/IEC 42006 Requirements for AIMS audit/certification bodies | ISO/IEC | Published 2025-05 (1st ed.); guidance, not certifiable (checked 2026-12-03, iso.org listing) | current | Paid | S18 |
| R-CO-ADMT | Colorado SB 26-189 (repeals and re-enacts SB 24-205) | Colorado | Signed 14 May 2026; effective 1 Jan 2027 | current; AG rules pending | Free | S19 |
| R-NYC-144 | NYC Local Law 144 (2021) + DCWP rules | NYC | Enforcement from Jul 2023. Admin. Code 20-873: up to $500 first violation, $500–$1,500 later; each day of use a separate violation (checked 2026-12-03 via secondary copies; amlegal blocked) | current | Free | S20 |
| R-TX-TRAIGA | Texas HB 149 (TRAIGA) | Texas | Signed 22 Jun 2025; effective 1 Jan 2026; AG enforcement; 36-month sandbox (checked 2026-12-03, capitol.texas.gov bill pages + law-firm summary) | current | Free | S21 |
| R-IN-DPDP | Digital Personal Data Protection Act 2023 + Rules 2025 | India (MeitY) | Rules notified 13 Nov 2025; phased | current, phased (conflicting dates) | Free | S22 |
| R-OECD | OECD AI Principles | OECD | 2019, updated 2024 | current | Free | S23 |

## 3. Core crosswalk (excerpt; full table in `data/crosswalk.csv`)

| Governance task | EU AI Act | NIST AI RMF | ISO/IEC 42001 | GDPR | Colorado SB 26-189 |
|---|---|---|---|---|---|
| Know what AI you have (inventory) | Role determination Art. 3; classification Art. 6 | MAP | Cl. 4 context; scope | Art. 30 records (personal data processing) | Identify ADMT used in consequential decisions |
| Classify risk | Art. 5 prohibited; Art. 6 + Annex III high-risk; Art. 50 transparency | MAP 1–5 | Cl. 6.1 risk assessment | Art. 35 high-risk processing | "Consequential decision" scope |
| Impact assessment | Art. 27 FRIA (certain deployers) | MAP / MEASURE | AI system impact assessment (Cl. 6.1) | Art. 35 DPIA | Per statute and AG rules (**verify**) |
| Human oversight | Art. 14 (provider design); Art. 26 (deployer assignment) | MANAGE | Annex A controls (paraphrase only) | Art. 22 safeguards | Per statute (**verify**) |
| Transparency / notice | Art. 13 (to deployers); Art. 50 (to people) | GOVERN / MAP | Annex A | Arts. 13–15 | Notice obligations (**verify** exact text) |
| AI literacy / competence | Art. 4 as amended (support measures) | GOVERN 2 (roles, training) | Cl. 7.2 competence; 7.3 awareness | Art. 39(1)(b) DPO awareness-raising | — |
| Monitoring / incidents | Art. 72 post-market monitoring; Art. 73 serious incidents; Art. 26 deployer monitoring | MANAGE 4 | Cl. 9 performance evaluation; 10 improvement | Arts. 33–34 breach | AG enforcement, cure period |

Rows marked **verify** must be confirmed against the primary text by the Lead SME before they appear in learner-facing content.

## 4. Common mistakes and failure scenarios (case-study seeds)
Original composite scenarios, not real incidents:
1. A company assumes it is only a "deployer", but it substantially modified a third-party model and rebranded it. It may now carry provider obligations (AI Act Art. 25 value-chain rules; verify exact wording).
2. An HR team buys a CV-ranking tool, skips the bias audit and candidate notice, and posts NYC roles (LL 144 exposure).
3. A DPIA is done for the data but nobody assesses the decision impact. GDPR Art. 22 and the AI impact assessment are confused.
4. An AI literacy programme exists, but there are no records of who completed what. The company can't evidence its Art. 4 measures.
5. Prohibited-practice blind spot: emotion-recognition features in workplace monitoring software (Art. 5).
6. A vendor contract lacks the instructions-for-use, logging and incident-notification flow-downs needed for deployer duties (Art. 26).

## 5. Review schedule
| Trigger | Action | Owner |
|---|---|---|
| Monthly | Automated watch of EUR-Lex, AI Office, NIST, iso.org, Colorado AG, state legislatures (`14_` J-08) | AI |
| New amendment / guidance | Impact ticket listing affected claims, lessons and questions | AI drafts; SME approves |
| Quarterly | Full source re-verification; status update in `21_` | SME |
| Annually | Curriculum re-baseline | SME + instructional designer |
