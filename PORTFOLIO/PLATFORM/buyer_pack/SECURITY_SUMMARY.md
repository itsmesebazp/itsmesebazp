# Security & data summary (one page, for corporate buyers)

**Status:** DRAFT for owner approval. Describes the platform as built on 2026-12-03. Items marked **[at launch]** depend on deployment choices the owner has not made yet. Don't send this to a buyer until every [at launch] item is true.

**Product:** Equality Consultation learning platform: self-paced online courses with auto-graded quizzes and a signed Certificate of Completion.

| Area | What we do |
|---|---|
| **Data we hold** | Learner name and work email; organisation name and administrator email; quiz and assessment answers, scores and dates; certificate records. **No** passwords, no payment card data, no special-category data. Learners never upload files |
| **Sign-in** | Passwordless. One-time sign-in links (random 256-bit tokens), valid for a short time, usable once. Session cookie is `HttpOnly`, `SameSite=Lax` and `Secure` over HTTPS |
| **Access control** | A learner sees only their own progress. A company administrator sees only their own company's learners. Owner console is protected by a separate secret key and short-lived session |
| **Certificates** | Each certificate is signed with HMAC-SHA256. Anyone can verify it at `/verify/<id>`; tampered or revoked certificates show as invalid. Verification shows only name, course, date and status |
| **Assessment integrity** | Correct answers are never sent to the browser. Each attempt draws its own questions, can be submitted once, and is recorded |
| **Audit trail** | Company creation, seat changes, enrolments and certificate issuance are written to an audit log |
| **Encryption in transit** | HTTPS everywhere **[at launch]** (Cloudflare and Railway provide TLS). Security headers: `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy` |
| **Hosting** | Main site on Cloudflare Pages; app and database on Railway, US region **[at launch]**. Both are SOC 2 Type II providers (**UNVERIFIED for Railway**: check railway.com/legal before quoting) |
| **Encryption at rest** | Provided by the hosting platform's disk encryption **[at launch; confirm with Railway]** |
| **Backups** | Daily copy of the database to separate storage, kept 30 days **[at launch; not yet set up]** |
| **Email** | Sign-in links and notices are sent through a transactional email provider (Resend or Postmark) **[at launch]** |
| **Sub-processors** | Railway (app hosting), Cloudflare (site, DNS), email provider, payment provider (Stripe, for individual purchases) **[at launch]** |
| **Retention** | Certificate records kept so they stay verifiable. Other learner data deleted or anonymised after the access period plus a retention period **[period to confirm]**. Deletion on request |
| **Incidents** | We notify affected customers without undue delay, and within 72 hours of confirming a breach affecting their personal data |
| **Data processing agreement** | Available on request (`DPA_TEMPLATE.md`) |
| **Not in place yet (say so if asked)** | SOC 2 / ISO 27001 certification of our own; SSO/SAML; penetration test; data residency outside the US |

Contact: security questions to the company contact email.
