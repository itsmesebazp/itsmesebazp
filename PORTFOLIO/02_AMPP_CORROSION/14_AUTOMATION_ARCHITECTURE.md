# 14 — Automation Architecture

**Version:** 1.0 · **Effective:** 2026-12-03

Identical to business 01; shared components in `PLATFORM/`:

| Function | Component | Human step |
|---|---|---|
| Enrolment and seats | `/owner/companies`, `/admin` | Owner creates company (until Stripe) |
| Lessons, quizzes, final | Program loader + quiz engine | None |
| Certificates | `app/certificates.py` (HMAC-signed, per program) | None |
| Verification | `/verify/{id}` | None |
| Email | Outbox table → provider | Provider setup |
| Reporting | `/admin/report.csv` | None |

New for this program: a per-learner **PDH log export** (CSV of certificates with hours), built on the certificate table. Estimated half a day.
