# Governed AI Academy: learning platform (MVP)

What it does:
- **Owner console** (`/owner`): create a customer company and its number of seats. You get an admin sign-in link.
- **Company admin** (`/admin`): add employees up to the seat limit, see each person's progress, download a CSV completion report.
- **Learner** (`/learn`): 8 lessons, auto-graded quiz per module, a 20-question final drawn at random. Grading happens on the server, so answers never reach the browser.
- **Certificate**: issued automatically when all 8 modules and the final (≥ 75%) are passed. Signed with HMAC.
- **Public verification** (`/verify/<id>`): anyone can check a certificate is genuine and not revoked.

Run locally (from `PORTFOLIO/01_DPCERT_RESPONSIBLE_AI`):
```
pip install -r app/requirements.txt
OWNER_KEY=choose-a-secret CERT_SIGNING_KEY=choose-another-secret uvicorn app.main:app --port 8000
```
Tests: `python3 -m unittest discover -s tests`

Not built yet: payments (Stripe), automatic emailing of sign-in links (admins copy links for now), password/SSO login, revocation UI.
Hosting needs a persistent disk for the SQLite file (or a hosted database).
