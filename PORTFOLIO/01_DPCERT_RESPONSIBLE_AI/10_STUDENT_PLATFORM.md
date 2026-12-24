# 10 — Student Platform & Technology Stack

**Version:** 1.0 · **Principle:** buy established platforms; build only the differentiators (question engine, certificate verification, evidence-pack reporting, grounded tutor).

## 1. Stack evaluation (prices **UNVERIFIED**, confirm at signup; see `16_`)
| Component | Shortlist | Choice for validation sprint | Why |
|---|---|---|---|
| LMS | LearnWorlds, Thinkific, Teachable, TalentLMS (B2B), Moodle Workplace | **LearnWorlds or TalentLMS**: decide on B2B group/seat management + SCORM export + API | Corporate seat management and reporting are mandatory for P2 |
| Website / landing | Webflow, WordPress | Webflow | Fast landing-page tests |
| CRM | HubSpot Starter, Pipedrive, Attio | HubSpot Starter | Email + pipeline + forms in one |
| Payments / invoicing | Stripe (cards, invoices, tax), plus PO/invoice for corporates | Stripe + Stripe Invoicing | Card + net-30 invoices |
| Email marketing | HubSpot (bundled) | — | — |
| Scheduling | Cal.com / Calendly | Cal.com | Discovery calls, clinics |
| Video | Vimeo / Bunny Stream / LMS-native | LMS-native | Fewer integrations |
| AI tutor + support | Claude API with retrieval over approved KB | Claude API (latest model) | Grounded answers with labels (`14_` §F) |
| Exam engine | LMS quiz + `tools/qbank.py` export | LMS quiz for P2; qbank-generated pools for P1/P3 | Keeps item metadata under version control |
| Certificates + verification | `tools/certificate_service.py` + static verify page | Built | Must carry exact non-certification wording |
| Automation | Make / n8n / Zapier | n8n (self-host) or Make | Cost and auditability |
| Analytics | GA4 + LMS analytics + Metabase on CRM DB | — | — |
| Support desk | HubSpot inbox / Help Scout | HubSpot inbox | — |
| Accounting | QuickBooks Online / Xero | Either | — |
| Docs | Google Workspace | — | — |

## 2. Separation from other portfolio businesses
Separate brand, domain, LMS tenant, CRM pipeline (or separate HubSpot account), Stripe account (or Connect sub-account), knowledge base and credential rules. Shared: SSO identity provider, automation platform, BI warehouse (tenant-tagged), finance consolidation.

## 3. Learner journey (target UX)
Landing → free diagnostic (10 items, email-gated, consent captured) → results with study plan → course page → checkout (individual) or "team quote" → account auto-created → dashboard (progress, next lesson, tutor, clinic booking) → module checks → final + artefacts → certificate with QR verification → refresh reminder at 11 months.

**Employer dashboard (P1/P2):** seat allocation, completion by role/team, overdue list, CSV/PDF evidence-pack export (name, role, module, date, score, version, refresh due).

**As built (2026-12-04):** landing → free diagnostic (16 items, **not** email-gated: chosen to avoid collecting data before consent; change only with the owner) → course page → team order (email/quote) or online checkout (off until Stripe) → admin adds learners → learner dashboard, lessons, quizzes, practice and timed simulation, *My progress* (weak areas + study plan), glossary, *Ask the tutor* (off until an API key exists) → final → certificate with QR verification. Employer side: dashboard, printable completion report + CSV, monthly digest email. Reminders: `PLATFORM/tools/reminders.py` (start nudge at 7 days, continue nudge after 21 idle days, max 3; monthly admin digest). Clinics and the 11-month refresh reminder are not built.

## 4. Security & data
SSO/MFA for admins; least-privilege roles (learner, manager, instructor, SME, admin); encryption in transit and at rest (platform-provided); daily backups (platform + nightly CRM export); audit log table (`data/crm_schema.sql`); retention: learner records 7 years (**assumption**, confirm with counsel; E2659/IACET may set their own), marketing leads 24 months inactive then deleted.

---
**Update 2026-12-03:** the working app moved to the shared multi-program platform in `PORTFOLIO/PLATFORM/`. This business's course is now defined by `course/program.json`, `course/landing.html`, `site/lessons/`, `site/worksheets/` and `data/question_bank.json`. Certificates are issued under the Equality Consultation brand with IDs like `EC-AIG-2027-XXXXXX`.
