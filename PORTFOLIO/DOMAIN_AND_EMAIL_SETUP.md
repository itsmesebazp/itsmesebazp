# Domain, mailbox and email sending: setup guide (owner action)

**Prepared:** 2026-12-04. Buying, paying and signing up are owner actions. Do this **after** the name decision (`TRADEMARK_CHECK.md`) and ideally after the LLC exists (so accounts are in the company's name). About 1–2 hours in total, plus waiting for DNS.

**Why it matters:** the own-domain mailbox unblocks the DPCert application, all outreach (`01_…/PROSPECTS.md`), and trustworthy sign-in emails from the platform.

## What you'll have at the end
| Piece | Address (example) | Used for | Provider | Cost (check on the day) |
|---|---|---|---|---|
| Domain | equalityconsultation.com | Website, email | Cloudflare Registrar | about USD 10.46–11.17/yr for .com (third-party figures; at-cost pricing) |
| Mailbox | addresses (owner, 2026-12-06): **training@** (courses, seats, learners; platform `CONTACT_EMAIL`), **hello@** (general), **privacy@** (privacy requests; platform `PRIVACY_EMAIL`), **websites@** (AI & automation business), **admin@** (owner only, never shown publicly) | Partner and customer email, outreach | Google Workspace Business Starter | USD 7/user/month on the annual plan or 8.40 month-to-month (Google support page, 2026) |
| Platform email | learn@send.equalityconsultation.com | Sign-in links and invites from the app | Resend (already supported by the app) | Free tier about 3,000 emails/month, 100/day (third-party figures; confirm at resend.com/pricing) |

## Steps
1. **Buy the domain** on Cloudflare (dash.cloudflare.com → Domain Registration → Register). Turn on auto-renew and WHOIS privacy (default). This also puts DNS on Cloudflare, which DEPLOY.md assumes.
2. **Google Workspace:** sign up with the domain, create your user, then add aliases `hello@` (set it as `CONTACT_EMAIL` on Railway; the legal pages and site use it), `privacy@` and `security@`. Google shows the DNS records to add; in Cloudflare add:
   - **MX:** `smtp.google.com`, priority 1 (Google's current single-record setup).
   - **SPF (TXT on @):** `v=spf1 include:_spf.google.com ~all`
   - **DKIM:** in Google Admin → Apps → Gmail → Authenticate email → generate a 2048-bit key → add the TXT record `google._domainkey` → click *Start authentication*.
3. **DMARC (TXT on `_dmarc`):** start with `v=DMARC1; p=none; rua=mailto:dmarc@equalityconsultation.com` (make `dmarc@` an alias). After 2–4 weeks of clean reports, change `p=none` to `p=quarantine`. Gmail and Yahoo require SPF, DKIM and DMARC for bulk senders; small senders still benefit.
4. **Platform email (Resend):** create an account, add the **subdomain** `send.equalityconsultation.com` (keeps app mail separate from your mailbox's reputation), and copy its DNS records (MX + SPF TXT + DKIM TXT on the subdomain) into Cloudflare. When it shows *Verified*, set on Railway: `EMAIL_PROVIDER=resend`, `EMAIL_FROM="Equality Consultation <learn@send.equalityconsultation.com>"`, `EMAIL_REPLY_TO=hello@equalityconsultation.com`, and the API key as `EMAIL_API_KEY` (Railway variables only, never in chat or the repo). Until then the app stays in log-only mode and admins copy links by hand.
5. **Test:** send yourself an email from Gmail to a different provider and check "Show original": SPF, DKIM and DMARC should all say PASS. Then trigger a learner invite from the platform and check the same.
6. **Postal address** (CAN-SPAM, needed in every outreach email and in `POSTAL_ADDRESS`): a virtual mailbox or your registered agent's address, not your home.

## Outreach hygiene (before the first batch)
- Send outreach **one by one from your own mailbox**, not from the platform's Resend account (transactional only).
- Start slowly: 5–10 emails a day for the first two weeks; a new domain with sudden volume lands in spam.
- Every outreach email carries the postal address and an opt-out line; record opt-outs in the suppression list (`01_…/13_SALES_AND_CRM.md`) and honour them within 10 business days.

## After it's done, tell Claude
The domain and mailbox addresses, so Claude can: fill the placeholders in `01_…/sales/SALES_SHEET.html` and the prospect drafts, set `CONTACT` and legal-page addresses, draft the DPCert application email from the new address, and update DEPLOY.md.

## Sources (2026-12-04)
- Google Workspace prices: support.google.com/a/answer/15400543 (Google) · workspace.google.com/pricing
- Resend free tier: resend.com/pricing (confirm); third-party: activepieces.com/blog/resend-pricing-2026-free-tier-plans-and-limits
- Cloudflare .com price: whtop.com/plans/cloudflare.com/135912, domainoffer.net/tld/com/cloudflare (third-party; check the Cloudflare dashboard)
