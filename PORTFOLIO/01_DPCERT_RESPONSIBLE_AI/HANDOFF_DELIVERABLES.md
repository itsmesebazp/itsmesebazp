# Handoff §18 deliverables: where each one is (business 01, AI Governance)

**Checked:** 2026-12-04, against the original handoff (§4 file structure, §8–§11 engines, §18 the 29 deliverables, §20 A–F).
**Rule from the handoff:** deliverables must be working assets where the tools allow, not descriptions. "Built" below means it runs and has tests; "Document" means it is a written plan or register; "Owner" means it needs a person, money or a signature.

| # | Deliverable (§18) | Status | Where |
|---|---|---|---|
| 1 | Executive business summary | Document | `01_BUSINESS_OVERVIEW.md` (owner decisions in §0) |
| 2 | Verified market research | Document | `02_MARKET_RESEARCH.md`, `reports/AI governance training seat pricing.md` |
| 3 | Competitor analysis | Document | `03_COMPETITOR_INTELLIGENCE.md` (comparison matrix) |
| 4 | Demand evidence | Partly; Owner | 11 real accounts with public evidence (`PROSPECTS.md`, `data/prospects.json`). Paid demand is unproven until the first outreach batch is approved and sent |
| 5 | Official authorization pathway | Document | `04_AUTHORIZATION_AND_ACCREDITATION.md`, `PECB_42001_LI_MAPPING.md`, `PECB_CALL_NOTES.md` |
| 6 | Personal qualification requirements and costs | Document | `05_INSTRUCTOR_REQUIREMENTS.md`, `04_` |
| 7 | Company authorization requirements and costs | Document; Owner | `04_`, `PORTFOLIO/LLC_FORMATION_GUIDE.md` |
| 8 | Independent certification-body pathway | Document | `04_` (ANAB / ASTM E2659, later ISO/IEC 17024) |
| 9 | Industry knowledge base | Built | `06_INDUSTRY_KNOWLEDGE_BASE.md`, `data/reference_library.json`, `21_SOURCE_REGISTER.md`, `data/glossary.json` (43 sourced terms) |
| 10 | Curriculum and learning objectives | Built | `07_CURRICULUM.md`, `data/crosswalk.csv`, 8 lessons in `site/lessons/` |
| 11 | Student learning materials | Built | Lessons, 8 worksheet templates (`site/worksheets/`), glossary (public and in-course), printable study guide (`/learn/ai-governance/study-guide`). Not built: video (candidate) |
| 12 | Assessment question bank | Built | `data/question_bank.json` (252 items, every §9 field), `tools/qbank.py validate`; 16 items reserved for the public diagnostic |
| 13 | Website structure and landing pages | Built | `course/landing.html`, main site (`PLATFORM/site/build.py`), `/help`, `/ai-governance/glossary`, `/ai-governance/diagnostic` |
| 14 | Customer acquisition strategy | Document + Built | `11_`, `12_`; free diagnostic and glossary (lead magnets, SEO); drafts in `PROSPECTS.md` |
| 15 | Prospect database schema | Built | `data/crm_schema.sql`, `tools/lead_scoring.py` |
| 16 | CRM and sales pipeline | Built | `13_`, `data/pipeline.json`, `PLATFORM/tools/quote.py` (proposals with an owner-approval gate), `PLATFORM/tools/acquisition_dashboard.py` → `reports/ACQUISITION_DASHBOARD.html` |
| 17 | Automated enrollment workflow | Built (payments off) | Owner console → company → admin adds learners → sign-in links; Stripe checkout built and off until keys exist |
| 18 | Course delivery workflow | Built | Platform: lessons, quizzes, final, practice sets, timed simulation, *My progress* (weak areas, study plan, retake advice), reminders (`PLATFORM/tools/reminders.py`), AI tutor (off until an API key) |
| 19 | Certificate issuance workflow | Built | Signed Certificate of Completion, unique ID, QR, `/verify`, audit log, revocation |
| 20 | Customer support system | Built + Document | `/help` centre, escalation matrix (`15_`), tutor with labelled answers, error reporting on lessons |
| 21 | Automation architecture | Document + Built | `14_` (as-built notes), `22_AUTOMATION_RUNBOOK.md` |
| 22 | Technology stack and integration plan | Document + Built | `10_`, `PLATFORM/DEPLOY.md` (Cloudflare + Railway, Resend, Stripe, Anthropic) |
| 23 | Legal and compliance register | Document; Owner | `17_` (compliance + claims registers), legal page drafts, buyer pack (contract, DPA, security summary). Lawyer review is an owner action |
| 24 | Financial model | Built | `16_`, `tools/financial_model.py`, `data/financial_scenarios*.csv` (three scenarios) |
| 25 | Launch checklist | Document | `19_` §3, `PORTFOLIO/CHECKLIST.md` |
| 26 | Ongoing maintenance procedures | Document + Built | `20_CONTINUOUS_IMPROVEMENT.md`, `18_QUALITY_ASSURANCE.md`, `22_` (RB-04a), source watch `PLATFORM/tools/source_watch.py` → `reports/SOURCE_WATCH.md` |
| 27 | Human intervention requirements | Document | `22_` human-intervention register, `PORTFOLIO/OWNER_DECISIONS.md` |
| 28 | Risk register | Document | `19_` §4 |
| 29 | Go/no-go recommendation | Document | `19_` §1 and §5 (revised decision §0) |

## Handoff features checked beyond §18
| Handoff section | Feature | Status |
|---|---|---|
| §9 | Randomized practice tests, timed simulations, analytics, weakness identification, study plans, retake advice, "never guarantees a pass" | Built (2026-12-04) |
| §10A | Continuous discovery from job boards, news, procurement | **Not automated.** Discovery was done by hand from public sources. Automating it needs paid data feeds or scraping that respects site terms: decide after first revenue |
| §10C | Free diagnostic, free sample content, corporate landing page | Built (diagnostic, glossary, landing). Webinars, ads, referral and affiliate programs: not started (need the owner, money or a live site) |
| §10D | Proposals, quotes, follow-ups, renewal reminders; human approval for unusual pricing | Quotes built with the approval gate; learner reminders and admin digest built; sales follow-up emails are drafts only (owner sends) |
| §10F | AI tutor that separates official requirements, course explanations, recommendations and interpretations | Built, off until the owner adds an API key |
| §10H | AI support agent with escalation | Help centre and escalation built; the tutor answers course questions; account and refund questions go to a person |
| §11 | Acquisition dashboard with the 12 metrics | Built; shows n/a where there is no data yet |
| §8 | Levels 1–4 | Level 2/3 course built; other levels are candidates in `07_` (not decided; owner decided mid-market first) |
| §13 | Separate branding/domain per business | Deliberately shared under one brand (owner decision 2026-12-03) |
