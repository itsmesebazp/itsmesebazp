# 18 — Quality Assurance

**Version:** 1.0

## 1. QA controls
| ID | Control | Frequency | Approver |
|---|---|---|---|
| QA-01 | Every factual sentence in learner content carries a claim ID resolving to `21_SOURCE_REGISTER` with acceptable status | Each release | SME |
| QA-02 | Content release approval: SME signs version, effective date and diff | Each release | SME |
| QA-03 | Item review: accuracy, single defensible key, distractor quality, source pinpoint, bias/accessibility | Before `sme_approved=true` | SME + 2nd reviewer |
| QA-04 | Copyright check (no standard text, no third-party course or exam content) | Each release | SME |
| QA-05 | Pass-mark setting (modified Angoff, ≥ 3 judges) and any change to it | Initial + annual | SME panel (human only) |
| QA-06 | Item statistics review (p, rpb) after 100 responses | Monthly | SME |
| QA-07 | Certificate audit: sample 5% issued certificates against gates | Monthly | Ops human |
| QA-08 | AI tutor accuracy sampling (20 conversations/week); target ≥ 98% correct + correctly labelled | Weekly | SME |
| QA-09 | Claims audit of site, ads, templates vs `17_` | Monthly | Ops human |
| QA-10 | Accessibility check (automated + manual on new pages) | Each release | Tech |

## 2. Course version record (template)
| Field | Example |
|---|---|
| Course | P1 AI Governance Practitioner |
| Version | 1.0.0 (semver: major = learning-outcome change; minor = content update; patch = fix) |
| Effective date | — |
| Review date | effective + 3 months |
| Source register version | 21_ v1.0 |
| Approved by / date | — |
| Revision history | — |

## 3. Quality KPIs
Completion rate P1 ≥ 60% (corporate) · artefact pass rate monitored for > 95% (too easy) or < 50% (unclear) · NPS ≥ 40 · content-error reports resolved ≤ 10 business days · refund rate ≤ 5%.

## 4. E2659 readiness (for Opportunity #23, Year 2)
Keep from day 1: needs analysis (`02_`), documented learning outcomes (`07_`), assessment aligned to outcomes (`09_` coverage), pass standard rationale (QA-05), records of completion (`crm_schema.certificates`), complaint and appeals logs (`15_`), and periodic programme review (`20_`). ASTM E2659 requirements themselves must be read from the purchased standard: **not reviewed this session**.

## 5. Content fact-check log
**2026-12-04: full pass, 8 lessons + 252 items** (181 dated or legal claims extracted and compared with `21_SOURCE_REGISTER.md`).
- **Confirmed, no change:** EU AI Act OJ 12 Jul 2024 / in force 1 Aug 2024; original Art. 113 timetable (clearly labelled "as originally adopted" in m01) and Digital Omnibus dates (S12: Annex III 2 Dec 2027, Annex I 2 Aug 2028, new prohibitions 2 Dec 2026, Art. 50 marking grace to 2 Dec 2026); original vs amended Art. 4 wording (m07); NIST AI RMF Jan 2023; ISO/IEC 42001 Dec 2023, 42005 May 2025; GDPR 25 May 2018; CJEU C-634/21 and C-203/22; NYC LL144 (enforced 5 Jul 2023, 10 business days' notice, $500 / $500–1,500 penalties); Texas TRAIGA 1 Jan 2026; Illinois HB 3773 1 Jan 2026; CPPA ADMT 1 Jan 2027; Canada AIDA lapsed 6 Jan 2025. Bank items quoting old dates (GAA-P1-023, 031, 053, 055, 057, 199) use them only as distractors or explicitly historical framing.
- **Fixed:** Colorado enforcement stay. The 27 Apr 2026 order in *X.AI LLC v. Weiser* is a **stipulated stay** (magistrate judge's minute order granting a joint motion), not a court-imposed injunction; it runs to 14 days after a ruling on xAI's future preliminary-injunction motion. AG rules adopted 19 Nov 2026. Updated m08 (penalties table), m03 (rules adopted), GAA-P1-120 stem (v1.3), S19.
- **Still UNVERIFIED (re-check before launch):** docket after 22 Nov 2026 (xAI motion possibly due ~17 Dec 2026 if 19 Nov counts as "final adoption"); Colorado rules' publication and final date; whether the Commission's high-risk guidelines (draft May 2026) are final.
- **Next scheduled pass:** before launch, and then quarterly (`20_`).
