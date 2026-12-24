# Deploying Equality Consultation

**Status:** prepared, **not deployed**. Deploy only after the owner approves going live.

## The setup

| Piece | Address | Where it runs | Cost |
|---|---|---|---|
| Domain | `equalityconsultation.com` | Cloudflare Registrar | About $10–15/yr (.com, at cost) |
| DNS, SSL, attack protection | | Cloudflare | Free |
| Main website (both businesses) | `equalityconsultation.com` and `www` | **Not deployed from this repo.** Built in the owner's `Website` folder and published with `deploy.bat` to the Cloudflare Pages project `equality-consultation` (owner, 2026-12-06). Its `tools/sync.py` reads our `programs.json` and each `course/program.json` | Free |
| Learning platform: sign-in, courses, admin, certificates, legal pages | `learn.equalityconsultation.com` **only** | Railway (this repo, root `PORTFOLIO`) | About $5–20/mo |
| Certificate QR codes and verify links | `learn.equalityconsultation.com/verify/<id>` (also `equalityconsultation.com/verify/<id>` via redirect) | Railway | |
| Email addresses | `training@` (courses, seats, learners; the platform's `CONTACT_EMAIL`), `hello@` (general), `privacy@` (privacy requests; `PRIVACY_EMAIL`), `websites@` (AI & automation business, not this platform), `admin@` (owner only, never shown) | Set up per `DOMAIN_AND_EMAIL_SETUP.md` | |
| Email sent from the domain | invites and sign-in links | Resend or Postmark (`EMAIL_PROVIDER`) | Free tier at the start |

**Why the domain must be ours before any certificate is issued:** every QR code points at `BASE_URL`. If that is a `railway.app` address, moving hosts later breaks every certificate already printed.

## 1. Domain (owner)
1. Cloudflare dashboard → Domain Registration → Register Domains → search `equalityconsultation.com`. A DNS lookup on 2026-12-03 found no registration (NXDOMAIN), so it looked available, but only the registrar's search confirms it. Buying it is a payment: owner only.
2. Turn on auto-renew and WHOIS privacy (included).

## 2. Learning platform on Railway (owner)
1. New Project → Deploy from GitHub repo → `itsmesebazp/itsmesebazp`.
2. Service → Settings → **Root Directory**: `PORTFOLIO`. (Not `PORTFOLIO/PLATFORM`: the platform reads each program's lessons and question bank from its business folder next to it.) Railway reads `PORTFOLIO/railway.json`: start command, health check at `/healthz`.
3. Service → **Volumes** → mount at `/data`. Without it every deploy wipes all learners and certificates.
4. Service → **Variables**:

| Variable | Value |
|---|---|
| `DB_PATH` | `/data/platform.db` |
| `OWNER_KEY` | long random secret (owner console at `/owner`) |
| `CERT_SIGNING_KEY` | long random secret. **Never change it**: every issued certificate would fail verification. Keep an offline copy. |
| `BASE_URL` | `https://learn.equalityconsultation.com` |
| `SITE_URL` | `https://equalityconsultation.com` |
| `CONTACT_EMAIL` | `training@equalityconsultation.com` (until that mailbox exists, `equalityconsultation@gmail.com`) |
| `PRIVACY_EMAIL` | `privacy@equalityconsultation.com` (defaults to `CONTACT_EMAIL`) |
| `POSTAL_ADDRESS` | required before any marketing email (CAN-SPAM) |
| `EMAIL_PROVIDER`, `EMAIL_API_KEY`, `EMAIL_FROM` | after the sending domain is verified; leave unset to keep email in log-only mode |

Generate secrets with `python3 -c "import secrets; print(secrets.token_urlsafe(48))"`.

5. Settings → Networking → Custom Domain → `learn.equalityconsultation.com`. Railway shows a CNAME target; add it in Cloudflare DNS (proxied).

## 3. Main website: not from this repo (owner decision 2026-12-06)
**Do not** connect this repo to Cloudflare Pages, and **never** put `equalityconsultation.com` or `www` on anything built here. The main site is a separate project (the owner's `Website` folder, `deploy.bat`, Pages project `equality-consultation`). It links into the platform and forwards `/signin`, `/verify`, `/verify/*`, `/learn`, `/learn/*` and `/ai-governance/diagnostic` to `learn.`; its `/ai-governance` and `/coatings` redirect to `/training`.

What this repo must keep stable for the main site's `tools/sync.py` (renaming any of these stops the owner's deploy):
- `PLATFORM/programs.json` and each `course/program.json` keys: `slug`, `title`, `summary` (shown **word for word**), `audience`, `frameworks`, `modules[].title`, `checkout` (`seat_price_usd`, `min_seats`, `tiers`, `max_online_seats`), `access_period`, `pass_mark`; plus the number of files in `site/worksheets`.
- No "certified", "accredited" or "certification" about our courses in any of those fields.

The old static marketing pages (`PLATFORM/site/`) were **dropped** (owner, 2026-12-11): course pages live on the main site and in the app on `learn.`.

## 4. Email (owner, after the domain)
- **Receiving:** Cloudflare → Email → Email Routing → `hello@` forwards to Gmail.
- **Sending (simplest): Gmail.** Railway variables `EMAIL_PROVIDER=smtp`, `SMTP_USER=equalityconsultation@gmail.com`, `SMTP_PASSWORD=<Google app password>` (owner pastes it in Railway), `EMAIL_FROM`, `EMAIL_REPLY_TO`. About 500 emails/day. If Railway's plan blocks outgoing SMTP, the outbox shows `failed` and we switch to Resend below.
- **Sending:** create a Resend (or Postmark) account, add the domain, copy the DNS records it gives into Cloudflare, then set the `EMAIL_*` variables on Railway. The API key goes in Railway's variables, never in the repo or chat.

## 5. Online checkout with Stripe (owner, optional; off by default)
Companies can already buy by email and invoice. Online checkout is built and tested but **switched off** until all of these are done:
1. **Owner decides the online price** per program and adds it to that program's `course/program.json`, e.g.
   `"checkout": {"seat_price_usd": 495, "min_seats": 5, "tiers": [[10, 445], [25, 395]], "max_online_seats": 49}` (AI program, owner-confirmed 2026-12-04). `tiers` lists [from seats, USD per seat]; `min_order_usd` is optional; orders above `max_online_seats` are quoted by email. Programs with status `coming-soon` can't be bought.
2. Create a Stripe account in the business's name (after the LLC and bank account exist). Owner only.
3. Stripe → Developers → Webhooks → add endpoint `https://learn.equalityconsultation.com/stripe/webhook`, events `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.expired`. Copy its signing secret.
4. On Railway set `STRIPE_SECRET_KEY` (use a **test-mode** key first) and `STRIPE_WEBHOOK_SECRET`. Keys never go in the repo or the chat.
5. Sales tax: read `PORTFOLIO/SALES_TAX_NOTE.md`. Only once Stripe Tax is set up, set `STRIPE_AUTOMATIC_TAX=1`.
6. Test with Stripe's test card 4242 4242 4242 4242: the company and the admin email must appear only after the webhook arrives. Then switch to live keys.

How it works: `/<program>/buy` takes company, admin email, seats and acceptance of the Terms → Stripe Checkout (invoice and billing address collected) → Stripe's signed webhook → the app checks the amount, creates the company and emails the admin a dashboard link. The browser redirect never grants access. Orders are listed at `/owner/orders`.

## 6. Waitlist for programs that aren't live (optional; off by default)
Set `WAITLIST_ON=1` to show a "Join the waitlist" form on every program whose status is not `live` (today that means the coatings program, which is `draft`. The AI program has its own landing page, which has no form). It stores email, optional company and seats, and the time of consent. Download at `/owner/waitlist.csv`; each row has a personal leave link. **Before emailing the list:** set `POSTAL_ADDRESS`, put the leave link in the email, and email only about the program they asked for (CAN-SPAM).

## 7. Daily reminders (after email works)
Add a Railway cron service (same image, schedule `0 14 * * *`) running `python3 tools/reminders.py --send` with the same `DB_PATH` volume. It sends at most 3 nudges per learner and one monthly summary per company admin; with no email provider it only logs to the outbox. Dry run any time without `--send`.

## 8. Course tutor (optional; off by default; owner decision)
Needs an Anthropic API key (usage is billed per question; about 30 questions per learner per day maximum). Add it on Railway as `ANTHROPIC_API_KEY` (never in the repo or chat), then set `TUTOR_ON=1`. Optional: `TUTOR_MODEL`, `TUTOR_DAILY_LIMIT`. The privacy page then lists the tutor and the AI provider automatically. Review 20 random answers a week (`22_` runbook).

## Adding a program
1. In the program's business folder create `course/program.json` (copy the AI governance one), `site/lessons/m01.html…`, `data/question_bank.json`, and optionally `course/landing.html` and `site/worksheets/`.
2. Add `{"content": "../<folder>"}` to `PLATFORM/programs.json`.
3. Run `python3 -m unittest discover -s tests` from `PLATFORM`. Push: Railway redeploys.

## Smoke test after deploy
1. `/healthz` returns `{"ok": true, "programs": [...]}`.
2. `/owner` → sign in → create a test company with 2 seats → add a second program with the + button.
3. Open the admin link → add yourself to both programs → pass module 1 of each.
4. `/verify` works on both domains.

## Backups
Download `/data/platform.db` regularly (Railway volume backups, or a scheduled copy). Certificates must stay verifiable for years.

- **Daily copy:** `python3 tools/backup_db.py --db /data/platform.db --out /data/backups --keep-days 30` (safe while the app runs; checks integrity; keeps the newest copy always). Run it from a Railway cron service or scheduled job **[owner approves at deploy]**.
- **Off-server copy:** a copy on the same volume doesn't survive losing the volume. Also download a copy weekly, or turn on Railway volume backups.
- **`CERT_SIGNING_KEY`:** store it in a password manager as well as in Railway. If it's lost, existing certificates can no longer be verified.
