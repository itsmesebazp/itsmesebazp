# 22 — Automation Runbook

**Version:** 1.0 · Commands run from `PORTFOLIO/01_DPCERT_RESPONSIBLE_AI/`.

## Local tools
| Task | Command |
|---|---|
| Run all tests | `python3 -m unittest discover -s tests` |
| Validate question bank | `python3 tools/qbank.py validate` |
| LO coverage report | `python3 tools/qbank.py coverage` |
| Generate a practice test | `python3 tools/qbank.py practice --n 10 --seed 1` (add `--approved-only` in production) |
| Score an attempt | `python3 tools/qbank.py score answers.json` |
| Lead-scoring demo (fictional data) | `python3 tools/lead_scoring.py demo` |
| Financial model | `python3 tools/financial_model.py` → `data/financial_scenarios.csv` |
| Certificate issue/verify | import `tools/certificate_service.py`; needs `CERT_SIGNING_KEY` env var |
| Create CRM DB | `sqlite3 crm.db < data/crm_schema.sql` |

| Learner and admin reminders | `cd PLATFORM && python3 tools/reminders.py` (dry run) · `--send` daily on the server |
| Corporate quote | `cd PLATFORM && python3 tools/quote.py --program ai-governance --company "…" --seats 12` |
| Acquisition dashboard | `cd PLATFORM && python3 tools/acquisition_dashboard.py --business ../01_DPCERT_RESPONSIBLE_AI --out ../01_DPCERT_RESPONSIBLE_AI/reports/ACQUISITION_DASHBOARD.html` |
| Source watch (monthly, and before each content release) | `cd PLATFORM && python3 tools/source_watch.py --business ../01_DPCERT_RESPONSIBLE_AI` → `reports/SOURCE_WATCH.md`; after a person re-reads a changed source, re-run with `--accept` |
| Tutor answer review (weekly) | `sqlite3 platform.db "SELECT at, question, status, answer FROM tutor_log ORDER BY random() LIMIT 20"` |

## Procedures
**RB-01: Verify DPCert (human-approved).** Run the procedure in `04_` §1. Record each reply in `21_` (S01/S02 rows). Decision: verified → open DPCert partner evaluation; not verified within 30 days → keep REJECT for P5.

**RB-02: Approve a campaign.** Check template against `17_` CR-*; check segment jurisdiction rules; set `campaigns.approved_by/approved_at`; set daily cap. Without `approved_by`, the sender job must mark outreach `blocked`.

**RB-03: Unsubscribe / erasure.** Add to `suppression` immediately; process within 10 business days (CAN-SPAM) or the statutory deadline for erasure; audit-log the action.

**RB-04: Content change release.** Follow `20_` §2; bump version; regenerate item pools; publish law-tracker entry.

**RB-04a: Monthly source check.** Run the source watch. For every "changed" row, re-read the source and open a `20_` §2 change if the substance changed. For "could not check" rows (EUR-Lex and ISO block automated requests), check by hand: EUR-Lex → the act → "Current consolidated version" date and any new amending act; ISO → the standard page "Life cycle" (stage, amendments). Fill any "no official URL" rows from the issuer's own site and record them in `21_`.

**RB-05: Certificate revocation.** Human decision only; set `revoked_at` and reason; verification page shows "revoked".

**RB-06: Incident (data / security).** Contain → assess personal-data impact → notify under applicable law (GDPR 72 h to the authority where required) → log.

**RB-07: Signing key rotation.** Annual or on suspected exposure. Keep the old key for verification of historic certificates (key ID in record: implement before launch).

## Human-intervention register
| Function | Why human | Frequency |
|---|---|---|
| Applications, payments, contracts (DPCert, PECB, IAPP, vendors) | Legal and financial commitment | As needed |
| Outbound campaign approval | Compliance risk | Per campaign |
| Non-standard pricing and terms | Commercial risk | Per deal |
| Content and item approval | Technical accuracy | Each release |
| Pass marks, appeals, revocations | Fairness and accreditation integrity | As needed |
| Discovery calls with buyers | Relationship sales | Weekly |
| Accreditation / recognition statements | Misrepresentation risk | Per change |
