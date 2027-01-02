# Stripe activation: answers to paste (owner action)

**Checked 2026-12-11 (read-only API call with the live key):** account "Equality Consultation", US, USD. **Payments and payouts are OFF** because the business details have not been submitted (`details_submitted: false`). No webhook, no Stripe Tax yet. Only the owner can submit these details (identity, tax ID and bank account are yours).

Where: dashboard.stripe.com → **Activate payments** (or Settings → Business → Account details).

| Stripe asks | What to enter |
|---|---|
| Type of business | **LLC** once it is formed (use the LLC's EIN). If you activate before the LLC exists: *Individual / sole proprietor* with your SSN, then update the legal entity in Stripe after the LLC is formed (Stripe supports this; the payout bank account must then match the LLC). Recommended: wait for the LLC, since HRCI, PECB and DPCert all need it too |
| Industry | Education → *Educational services* (or "Other educational services") |
| Website | `https://equalityconsultation.com/training` (the page must show prices, refund terms and a contact email before Stripe reviews it) |
| Product description | "Self-paced online compliance training courses (AI governance and AI literacy) sold to employers as per-learner seats, delivered on our learning platform. Customers pay online at order; access is delivered immediately by email after payment and lasts 12 months. Learners who pass receive a Certificate of Completion." |
| Statement descriptor | `EQUALITYCONSULT` (max 22 characters; shown on card statements). Shortened descriptor: `EQCONSULT` |
| Customer support email | `training@` your domain (forwarded to Gmail; see `PORTFOLIO/DOMAIN_AND_EMAIL_SETUP.md`) |
| Support phone | A number you are willing to show customers (a Google Voice number works); not your personal mobile |
| Support address | The postal address used for CAN-SPAM (virtual mailbox or registered agent), not your home |
| Bank account for payouts | The business checking account (in the LLC's name once it exists) |
| Two-step authentication | Turn on |

## After activation (in this order)
1. **Branding:** Settings → Branding → logo, accent colour, business name "Equality Consultation".
2. **Receipts:** Settings → Customer emails → turn on "Successful payments" and "Refunds".
3. **Stripe Tax:** only after reading `PORTFOLIO/SALES_TAX_NOTE.md`; then set `STRIPE_AUTOMATIC_TAX=1`.
4. **Webhook** (once `learn.` is deployed): Developers → Webhooks → endpoint `https://learn.equalityconsultation.com/stripe/webhook`, events `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.expired`. Copy the signing secret straight into Railway as `STRIPE_WEBHOOK_SECRET` (never into chat).
5. **Railway:** `STRIPE_SECRET_KEY` = the live secret key (Railway variables only).
6. **First real order:** buy 1 Level 1 seat ($129) with your own card, check the dashboard email arrives and the order shows in `/owner/orders`, then refund it in Stripe.

Note: the platform sends each order's price to Stripe at checkout (from `course/program.json`), so no products or prices need to be created in Stripe.
