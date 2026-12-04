# 14 — Automation Architecture

**Version:** 1.0 · **Current autonomy level:** 1 (Research) complete, 2 (Build) in progress. Levels are defined in the handoff (§17).

## 1. System map
```
             ┌──────────── Market discovery (J-01..J-04) ───────────┐
 public web ─▶ jobs / news / cert-body PR / procurement → evidence ─▶ CRM (accounts, evidence)
             └──────────────────────────────────────────────────────┘
                                         │ lead_scoring.py (J-05)
                                         ▼
  Claims check ─▶ Outreach drafts (J-06) ─▶ [HUMAN APPROVAL] ─▶ ESP send (cap, suppression)
                                         │ replies
                                         ▼
           Sales assistant: classify, book, needs form, proposal ─▶ [HUMAN if non-standard]
                                         ▼
     Stripe checkout / invoice ─▶ webhook ─▶ provision LMS seats ─▶ onboarding emails
                                         ▼
     LMS: lessons, checks, AI tutor (RAG over approved KB), clinics (Cal.com)
                                         ▼
     Completion webhook ─▶ eligibility gates ─▶ certificate_service.issue ─▶ verify page + QR
                                         ▼
     Employer evidence pack, renewal timers, NPS survey, analytics warehouse
                                         ▼
     Monitoring: regulatory watch (J-08), competitor watch (J-07), item analysis (J-09)
                 ─▶ change tickets ─▶ [SME APPROVAL] ─▶ content release
```

## 2. Scheduled jobs
| Job | Frequency | Does | Human gate |
|---|---|---|---|
| J-01 Jobs discovery | Daily | Query job feeds for governance keywords; create evidence rows | — |
| J-02 News discovery | Daily | Newsroom/RSS for AI launches, EU expansion | — |
| J-03 Cert-body announcements | Weekly | 42001 certification announcements | — |
| J-04 Procurement | Weekly | Tenders matching keywords | Bid/no-bid = human |
| J-05 Scoring | Daily | Rescore; expire evidence > 180 d | Weekly QA sample |
| J-06 Outreach drafting | Daily | Draft from approved templates only | **Campaign approval** |
| J-07 Competitor watch | Monthly | Prices, new courses, public reviews → `03_` | — |
| J-08 Regulatory watch | Daily (feeds), monthly (digest) | EUR-Lex / AI Office / NIST / ISO / CO AG / state bills → impact ticket listing affected claims, lessons and items | **SME approves changes** |
| J-09 Item analysis | Monthly | p-values, discrimination; flag items | SME retires or rewrites |
| J-10 Renewals | Daily | Day-300/330 reminders | Accounts > USD 10k reviewed |
| J-11 Backups / audit export | Nightly | CRM + certificate registry export | — |

**As built (2026-12-04), J-08:** `PLATFORM/tools/source_watch.py` fingerprints each official page in `data/reference_library.json` (text only, scripts stripped) and lists changed, unreachable and missing-URL sources with the questions and glossary terms that cite each, in `reports/SOURCE_WATCH.md`. It never edits content. Baseline recorded 2026-12-04: 7 pages fingerprinted; EUR-Lex (bot check) and ISO (403) must be checked by hand (RB-04a); ISO/IEC 42005 and 42006 still have no verified URL. Feeds and the impact ticket are not automated; run it monthly.

**As built (2026-12-04):** J-10 is `PLATFORM/tools/reminders.py` (run daily; learner nudges and a monthly admin digest; idempotent through the outbox). J-05 scoring is `tools/lead_scoring.py`; the J-01–J-04 discovery feeds are not automated yet (prospects were found and verified by hand from public sources, `PROSPECTS.md`). Dashboard: `PLATFORM/tools/acquisition_dashboard.py`.

## 3. Enrollment workflow (E)
1. Checkout or signed order → Stripe `payment_succeeded` / invoice `paid`.
2. Identity: email verification; corporate seats need the employer admin's allocation. P1 final adds a name attestation.
3. Prerequisite: P1 offers diagnostic; low score triggers a recommendation (not a block).
4. Create LMS user → assign course version → send onboarding → schedule clinic invites.
5. Reminders: 3 / 7 / 14 days of inactivity; manager digest weekly (corporate).

## 4. Course delivery (F): AI tutor contract
* Retrieval over `claims` with approved status only; each answer cites claim IDs.
* Every answer is labelled with one of: **Official requirement** (quotes or cites law or standard clause) · **Course explanation** · **Recommended practice** · **Unverified interpretation; ask your counsel**.
* Must refuse: legal advice on a learner's specific situation (redirect to counsel); revealing assessment answers; inventing certification requirements (for AIGP/PECB/DPCert it links the owner's official page).
* Logged, sampled weekly (20 conversations) by the SME for accuracy.

**As built (2026-12-04):** `PLATFORM/app/tutor.py`, route `/learn/<program>/ask`. Retrieval is BM25 over this course's lesson sections and glossary (no external sources); the model must answer only from those excerpts, in labelled parts (official / course / recommendation / interpretation), via a JSON schema; unknown labels are dropped. It refuses certification-body requirements and legal advice by instruction. Off unless `TUTOR_ON=1` plus an Anthropic API key on the server (owner decision: cost and vendor). Every question and answer goes to `tutor_log` for the weekly sample review; 30 questions per learner per day. The privacy page gains the tutor lines automatically when it is on.

## 5. Certificate issuance (G): implemented in `tools/certificate_service.py`
Gates: final score ≥ threshold · artefacts passed · live attendance (P1) · identity confirmed · payment cleared · artefact sign-off. Then: unique ID (`GAA-P1-2027-XXXXXX`), HMAC signature, registry row, verification URL + QR, PDF email, audit log. **Only `COMPLETION` type exists in the schema** (DB check constraint). P4 certificates come from PECB; DPCert from DPCert.

## 6. Support (H): see `15_`.

## 7. Autonomy roadmap
| Level | Entry criteria | Status |
|---|---|---|
| 2 Build | SME hired; brand + domain chosen | Started (tools, bank, schema, curriculum) |
| 3 Test | End-to-end test with 5 internal test learners: purchase → certificate → verification → refund | Not started |
| 4 Controlled launch | Claims register signed by counsel; human approves campaigns and content | Not started |
| 5 Autonomous ops | 3 months at Level 4 with 0 compliance defects; tutor accuracy ≥ 98% on sampled answers | — |
| 6 Portfolio | ≥ 2 portfolio businesses live | — |
