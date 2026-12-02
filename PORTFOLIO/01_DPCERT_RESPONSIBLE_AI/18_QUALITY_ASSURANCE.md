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
