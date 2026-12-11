# CLAUDE.md: read this first, every session

This repository is the owner's portfolio of online certification and training businesses, run under the umbrella brand **Equality Consultation**. Work lives in `PORTFOLIO/`. The root `README.md` is the owner's GitHub profile: **never edit it.**

**Memory protocol.** This file is the shared memory between sessions.
1. At the start of a session, read this file and `PORTFOLIO/CHECKLIST.md`.
2. Before acting on anything here, check Gmail (equalityconsultation@gmail.com) for replies on the open threads below.
3. Whenever the owner makes a decision, add a dated line to the **Decision log** in the same turn, and update **Open threads** and the checklist.
4. If the owner says something that conflicts with this file, the owner wins: update the file.

## Standing rules (owner, all still in force)
- **Claims:** we issue a **Certificate of Completion** only. Never say "certified", "accredited", "certification" or "approved by X" about our own courses. No partner or affiliation claims until a signed agreement exists.
- **No fabrication:** anything not confirmed is marked UNVERIFIED, with a way to verify it. Primary sources come first. Every business has a `21_SOURCE_REGISTER.md`.
- **Owner-only actions:** no payments, no signing, no applications submitted, no claiming approval, no deploying or going live, no buying the domain.
- **Email:** don't send outreach or partner emails without the owner's go-ahead for that specific email. Drafts are fine. CAN-SPAM and TCPA apply: no cold texts or calls.
- **Credentials:** keys go through `request_credential`, never chat. Treat the owner's personal details as private.
- **Git:** develop on branch `claude/cool-archimedes-ef3kow`; no pull requests unless asked; no model names in commits or code.
- **Main website contract:** the main site's `tools/sync.py` reads `PLATFORM/programs.json` and each `course/program.json` (`slug`, `title`, `summary` shown word for word, `audience`, `frameworks`, `modules[].title`, `checkout` keys, `access_period`, `pass_mark`, count of `site/worksheets` files). Never rename these keys; no "certified/accredited/certification" in them. Never put `equalityconsultation.com` or `www` on anything from this repo (details: `PLATFORM/DEPLOY.md` §3).
- **One business at a time:** finish one through to first revenue before going deep on the next (handoff rule; see checklist).
- **Don't decide for the owner** things they haven't decided. Mark them "candidate" or "to confirm" instead (e.g. course topics).

## Portfolio at a glance
| # | Business | Folder | Status |
|---|---|---|---|
| 01 | AI Governance & Privacy (merged #1 DPCert, #6 ISO AI, #18 IAPP) | `PORTFOLIO/01_DPCERT_RESPONSIBLE_AI` | Level 2 Running AI Governance built (8 modules, 252 items). Level 1 AI Literacy for Teams built (`level1/`, 4 modules, 64 items, $129; Pilot). Partner talks: PECB (accredited) and DPCert (unaccredited) |
| 02 | AMPP Corrosion & Coatings (merged #14) | `PORTFOLIO/02_AMPP_CORROSION` | Course built (8 modules, 160 items = 20/module, Pilot). AMPP declined US partners (2026-12-07); independent course only, go/pause to confirm |
| 03 | BICSI ICT Infrastructure | `PORTFOLIO/03_BICSI_ICT` | Research done; GO via BICSI CEC Provider Program. **No courses chosen yet** |
| 04+ | ASTM, AEE, NEHA, … (handoff §3 numbering, 26 total) | — | Not started |

Platform: `PORTFOLIO/PLATFORM`, one shared FastAPI app on `learn.equalityconsultation.com` (the main site is a separate project; `PLATFORM/site` is a local preview only). A program is added with one line in `PLATFORM/programs.json`. Tests: `cd PORTFOLIO/PLATFORM && python3 -m pytest -q`. Deploy guide: `PLATFORM/DEPLOY.md` (owner approval needed).

## Decision log (newest last)
- 2026-12-03 · #01: fully online, self-paced, auto-graded; no human grader; companies buy seats; certificate per learner; lean (no paid reviewers).
- 2026-12-03 · Merge #1, #6 and #18 into business 01.
- 2026-12-03 · Umbrella brand **Equality Consultation**, domain equalityconsultation.com (not bought). One shared platform for all programs. Cloudflare for domain/DNS/static site; Railway for the app.
- 2026-12-03 · Main-site UI redesigned (owner asked for better UI).
- 2026-12-03 · #02: merge #14 into it. Go ahead without expert review for now. Demand check approved. Build the course. Reach out to AMPP (sent).
- 2026-12-03 · Pitch decks: approved, **lightly tailored per industry**, at least for the AI program. Build only after a prospect replies positively. (Tailoring the curriculum per sector was proposed; **to confirm**.)
- 2026-12-03 · #03: **no courses decided.** The topic list in `03_BICSI_ICT/07_CURRICULUM.md` is candidates only.
- 2026-12-03 · AI certification model: **our own course, on our platform; the PECB exam is the built-in final step**; PECB issues the accredited ISO/IEC 42001 certification. Our own exam can never carry the PECB name (ISO/IEC 17024).
- 2026-12-03 · Trainer route (hire from PECB's network vs certify our own): **undecided.**
- 2026-12-03 · CPD and IACET **rejected** (not specific or professional enough). Long-term own credential: **ANAB** (ASTM E2659 certificate program, later ISO/IEC 17024).
- 2026-12-03 · Shared-memory setup: this file plus `PORTFOLIO/CHECKLIST.md`.
- 2026-12-04 · Course access period **12 months**. Refunds: **full refund within 14 days** if no more than **2 modules** done and no final attempt. Data retention: **2 years** after access ends (certificate records kept so they stay verifiable). Legal pages still need a lawyer before `LEGAL_FINAL=1`.
- 2026-12-04 · BICSI fee-schedule email: **hold** (stays a Gmail draft).
- 2026-12-04 · PECB call: owner chose **Monday Dec 8** (11:30–14:00 ET); acceptance sent to Albert. AMPP follow-up: owner said send (sent).
- 2026-12-04 · Company contract: **profit-first** (pay in advance, minimum order, unused seats expire, pass-through price increases, Additional Work billed, auto-renewal, remedies = access extensions) and **Provider may change dates** with notice. Keeps 12-month access and 14-day cancellation of unused seats.
- 2026-12-04 · Owner: "do all you can until completion" on the waiting-period list: PECB domain mapping, PECB exam step (pre-built), prospect list + email drafts (not sent), Stripe checkout (not connected), LLC guide, trademark check, manual accessibility checks, coatings waitlist (not live).

- 2026-12-04 · Waiting-period list done by AI (nothing live, nothing sent): PECB mapping (`01_…/PECB_42001_LI_MAPPING.md`; bridge-track options A/B/C **not decided**), exam step pre-built (off), Stripe checkout built (off; **online seat prices not set: owner decides**), coatings waitlist built (off), accessibility keyboard/reflow pass (3 fixes), prospects + drafts (`01_…/PROSPECTS.md`), `LLC_FORMATION_GUIDE.md`, `TRADEMARK_CHECK.md`.
- 2026-12-04 · Owner: the goal is **also to sell to large companies for multiple seats** (not only mid-market). Target = mid-market **and** large enterprises (2,000+). Enterprise needs (LMS/SCORM export, SSO, procurement terms, all-staff literacy course) listed as candidates; **which to build: to confirm**.
- 2026-12-04 · Owner (update): **mid-market first for now; large-company scale later.** Enterprise items (literacy course, SCORM export, SSO, PO terms, volume tiers) deferred until after first revenue.
- 2026-12-04 · Owner: **seat prices confirmed** from market research: **$495/seat (5–9), $445 (10–24), $395 (25–49), quote 50+; minimum 5 seats** (`01_…/reports/AI governance training seat pricing.md`). Sales sheet `01_…/sales/SALES_SHEET.html`. Individual price and course name still **to confirm**.
- 2026-12-04 · Owner: **send BICSI** fee-schedule email (hold lifted; sent). **Follow-up to Albert** (PECB) sent asking him to confirm Dec 8 (or Dec 9/10) and send the Zoom invite.

- 2026-12-04 · Owner: **hold business 03 (BICSI) course building until AI Governance (01) makes its first sale.** C1 + C2 remain the suggested pilot (candidates, not chosen). #04 ASTM also waits.
- 2026-12-04 · Owner asked for an **example pitch deck** (before any prospect reply). Built as a sample tailored to HR tech (11 slides): artifact https://claude.ai/artifact/8ttvHoTUcfNtQXWBgzngC3, source in `01_…/sales/sample_pitch_deck/`. Not sent to anyone; placeholders for company, course name and contact.
- 2026-12-04 · Owner: **ask ANAB for a price; aim to accredit all our own tiers** (ASTM E2659: Level 1 literacy, Level 2 governance, Level 3 exam readiness; Level 4 is PECB's and can't be ours). No ANAB email is published where we can read it, so the inquiry is a **Gmail draft for the owner to paste into ANAB's web form or use on a call** (not sent). Tier names requested: family-name candidates in `TRADEMARK_CHECK.md` §6 (**to confirm**).
- 2026-12-04 · Owner: **family name = "Equality Consultation"** (not Clauseline). Course names: three candidate sets given (`TRADEMARK_CHECK.md` §6); **to confirm**. "AI Governance in Practice" dropped: The Corporate Governance Institute sells "Certificate in Implementing AI Governance in Practice" at 495.
- 2026-12-04 · Owner: **course names chosen (set 1):** Level 1 **AI Literacy for Teams**, Level 2 **Running AI Governance** (renamed from "AI Governance Practitioner" on site, sales sheet, quote, sample report, deck, ANAB draft), Level 3 **AI Governance Exam Readiness**. Levels 1 and 3 are still unbuilt candidates. USPTO check still to do.
- 2026-12-04 · Owner: **add tagline "Compliance and technical training"** under the Equality Consultation name (site header, footer and page titles; sales sheet; quotes). Set by `BRAND_TAGLINE`; hidden in the phone header only.
- 2026-12-04 · Owner: UI stays; **website wording rewritten** (home + AI course page): buyer-focused copy, rule deadlines, records for auditors. Removed unsupported claims ("Most popular", unset $36 literacy price, "seats move with your team", "same day"). Added access/refund FAQ.
- 2026-12-06 · Owner: **go with IAPP/ISACA continuing-education self-reporting** ("low-hanging fruit; begin selling toward their clients"). Done: certificate and verify page show "Course length: about N hours"; FAQ on the AI page + sales-sheet line (no affiliation claimed); prospect Draft A line + new Draft C for risk/audit leads (not sent). HRCI ($525/yr after LLC) and SHRM ($500/2 yr, company must be 1 year old): **to confirm**. Research: `01_…/reports/CE_CREDIT_OPTIONS.md` (S61–S67).
- 2026-12-06 · Owner: **send the ANAB price request** (approved; no ANAB email exists, so the owner pastes the Gmail draft into ANAB's web form or phones). **Ask Albert (Dec 8)** whether our Level 1 can lead straight into the PECB 42001 Foundation exam, with registration from our platform (K12). **IAPP:** not contacted before; AIGP voucher/integration questions drafted to fulfillment@iapp.org (draft, owner to approve sending). **Level 1 (AI Literacy for Teams): build it now and sell it to HR teams**, reversing the earlier "after first revenue" deferral; pursue **HRCI** pre-approval for it (needs the LLC and $525; owner pays). SHRM waits until the company is 1 year old. Level 1 content outline: **candidate, owner to confirm**.
- 2026-12-06 · Owner: "keep moving forward". **Level 1 built as a draft** (`01_…/level1/`, program `ai-literacy`, code AIL; 4 lessons, 58 items, about 2 h; status coming-soon, no checkout). ANAB draft updated (Level 1 now about 2 h, built). Level 1 price: **to confirm** (candidate $129 list; S72). IAPP email: still a draft (no send approval yet).

- 2026-12-06 · Owner: **Level 1 price approved**: $129 list, $99/seat (5–24), $79 (25+); site status set to Pilot (checkout off until go-live). **IAPP email sent** (owner OK). "Make the four modules the best": quality pass done (six vendor questions, before/after prompt, four-fifths rule, *Mobley v. Workday*, Illinois rules corrected to proposed, reply template, two CSV worksheets; bank 64 items with "why not" explanations, balanced letters, no longest-answer cue).

- 2026-12-06 · Owner: **outreach voice**: friendly, upbeat, straight to the point, presented as new, with the **equality / level-the-playing-field** message. House-voice rules and new Drafts D (Level 1, HR teams) and A2 (Level 2) in `01_…/PROSPECTS.md` §3 (not sent). "Credentialing" wording not used: claims rule stands (Certificate of Completion only). Single-seat $695 on the course page: still **to confirm** (D2).

- 2026-12-06 · Owner: **Level 1 outreach mostly in Illinois, California and Colorado.** State drafts D-CA, D-IL, D-CO in `01_…/PROSPECTS.md` (not sent). New York City suggested as a fourth market: **candidate, to confirm**. Level 2 outreach stays nationwide (42001/EU buyers).

- 2026-12-06 · Owner: **one website for everything.** The main site `equalityconsultation.com` (and `www`) is a separate project (owner's `Website` folder, `deploy.bat`, Pages project `equality-consultation`); **this repo never deploys to it**. Platform only on `learn.equalityconsultation.com`. Addresses: training@ (courses; `CONTACT_EMAIL`), hello@, privacy@ (`PRIVACY_EMAIL`), websites@ (AI & automation business), admin@ (never public). Outreach links: `/training`, `/contact?type=training&topic=…`. DEPLOY.md §3 rewritten. Old `PLATFORM/site` marketing pages: new address or drop, **owner to decide**.

- 2026-12-06 · Owner: **broaden targeting**: no company-size limit for Level 1 or Level 2 and no per-state cap (the 10–15 per state was only a first batch). Level 1: any employer that hires (IL/CA/CO focus stands). Level 2: any company with 42001 or EU exposure, nationwide. Scale plan (volume lists from public sources, domain warm-up, partner channels) in `01_…/PROSPECTS.md`.

- 2026-12-06 · Owner: "go" on volume lists. Built `01_…/data/leads/`: **2,064 IL/CA/CO employers** (Level 1), **333 ISO/IEC 42001 companies** (147 likely US; Level 2), **71 hiring-AI vendors/employers** from NYC bias audits (partners). Signals to confirm and contact routes to fill before sending; a paid contact-data tool (Apollo/ZoomInfo) is **owner to decide**. Colorado SB 26-189 verified from the session law: no size exemption, from 1 Jan 2027 (S74); Illinois threshold still UNVERIFIED (ilga.gov down).

- 2026-12-06 · Owner: "do all you can" (timed run). Done: pilot end-to-end check on all 3 real programs (`PLATFORM/tools/pilot_e2e.py`, 30/30) and a fix so the verify page hides details of an altered certificate (test added); ANAB readiness pack (`01_…/ANAB_READINESS_PACK.md`); Level 2 leads enriched from Wikidata (61 of 147 likely-US rows have a website, 18 a headcount; name matches UNVERIFIED, committed later the same day); Gmail checked (no new replies). Illinois threshold still UNVERIFIED (ilga.gov 503).

- 2026-12-06 · Owner: **"make sure we have a model similar to Google's Harness2"**, applied to the **course AI tutor**. Built `PLATFORM/tutor_harness/` + `tools/tutor_harness.py`: the model stays fixed; prompt and retrieval settings are tested on a fixed 50-question set (train/test), a change is kept only if train improves, test doesn't fall and nothing that passed breaks; every attempt logged in `LESSONS.md`. Free retrieval round run (no change beat the defaults). **Paid rounds need the API key (secure form) and the owner's OK to spend**; not run.

- 2026-12-06 · Owner: **"do everything that's recommended, don't ask"**: paid tutor rounds approved (about USD 1.50–3 per round). Blocked: a Claude API key can't be saved through the secure form (Anthropic hosts excluded); the owner must add `ANTHROPIC_API_KEY` as an environment variable in the cloud environment settings (readable by every session and command in that environment), then start a new session and run `python3 tools/tutor_harness.py loop --rounds 3 --spend`. Gmail checked (no new replies). AMPP and PECB scheduled checks updated (no duplicate AMPP follow-up; PECB call confirmed Tue Dec 8, 1:00 PM ET). Illinois threshold still UNVERIFIED (ilga.gov unreachable).

- 2026-12-11 · Owner: PECB meeting **did not happen; reschedule**, citing the owner's military deployment; owner free any time Dec 14, 15, 18, 19. Sent to Albert. AMPP declined US partners (Dec 7, recorded); coatings go/pause = D13.

- 2026-12-11 · Owner: **domain already owned** (equalityconsultation.com) and **Stripe account is up**. Set up a personal cloud environment `itsmesebazp` (limited network) so the Stripe key is not on Default. The key saved there is **live-mode** (checked read-only: $0 balance, no products); **no Stripe writes until a test-mode key replaces it** (owner swaps it in the environment's network secrets). Owner asked for: HRCI pre-approval needs, DPCert needs, step-by-step domain email forwarding to Gmail, options for quick decisions D2/D8/D9/D10/D13, and a view on the PECB agreement (not yet received; comes after the meeting).

## Open threads (who we're waiting on)
| Thread | Status | Next action |
|---|---|---|
| **PECB**: Albert Prelvukaj, noram@pecb.com, Team Leader North America | 10 follow-up questions sent 2026-12-03. Call was set for Tue Dec 8, 1:00 PM ET. **Did not happen** (owner on military deployment). **Reschedule email sent 2026-12-11** (owner asked): apology citing the deployment; owner free any time Mon Dec 14, Tue Dec 15, Fri Dec 18, Sat Dec 19 (noted PECB doesn't work Fridays); asked for the Zoom link in the reply. Earlier draft deleted. Reseller Agreement comes *after* this first meeting. Note: Dec 8 is a Tuesday; our emails said Monday, and our Dec 9/10 offer was Wed/Thu. Albert resolved it; no correction needed. PECB does not work on Fridays | Owner joins the call. Call notes ready: `01_…/PECB_CALL_NOTES.md`. **Key question:** can partners use their own course material with the PECB exam, and can we register or deep-link learners from our platform? PECB is closed Dec 25 – Jan 10 |
| **DPCert**: cert@dpcert.org | Replied 2026-12-03: application must come from an own-domain email; instructors must hold each credential they teach; USD 1,000/yr incl. 20 vouchers. **Unaccredited** | Blocked on domain + mailbox. Thank-you reply **drafted in Gmail 2026-12-04 (not sent; owner decides)**. Signature links pmcert.org: verify before paying |
| **AMPP**: Amelia Trial, Manager, Educational Ecosystems and Partnership Enablement | **Declined 2026-12-07**: AMPP is not taking new US training partner or licensee relationships (A20). Other questions unanswered | Closed. Coatings course can only run as an independent course; go/pause is **owner to decide** (D13). Re-ask in 12 months. Scheduled: X.AI v. Weiser docket check Dec 17 |
| **BICSI**: CECProviderApp@bicsi.org | Fee-schedule questions **sent 2026-12-04** (owner lifted hold). **Replied 2026-12-04** (Christopher Hobbs, Director, Training Delivery): timed agenda sets seat time; Course ID + CECs must be on the certificate; verification link/QR allowed. **Fee schedule not sent** (recorded A02a, A02b) | On hold until 01 sells (owner). When courses are chosen, ask again for the fee schedule |
| **ANAB** (certificate accreditation, ASTM E2659): Caitlin O'Connell, Senior Accreditation Manager, 202-384-0184; Turan Ayvaz, Senior Director, 202-331-3635 (from ANAB's How-to-Apply page via search, 2026-12-04) | Quote request **drafted in Gmail 2026-12-04**; owner submits via the form at anab.ansi.org/credentialing/certificate-issuers/how-to-apply or by phone | Record the estimate in `01_…/04_` and `21_` (S60) |
| **IAPP AIGP** | Voucher/integration questions **sent 2026-12-06** to fulfillment@iapp.org (owner approved; address from IAPP's OneTrust certification page via search). Awaiting reply. **AIGP is not ANAB-accredited** (iapp.org checked 2026-12-03; only CIPM, CIPP/E, CIPP/US, CIPT are) | Never call AIGP "accredited" |

## Where things are written
- Each business: 22 files `01_…`–`22_…`. Owner decisions sit in `01_BUSINESS_OVERVIEW.md` §0. Partner and authority facts are in `04_AUTHORIZATION_AND_ACCREDITATION.md` and `21_SOURCE_REGISTER.md`. Gates are in `19_LAUNCH_CHECKLIST.md`.
- Everything still to do, across all businesses: `PORTFOLIO/CHECKLIST.md`.
- **What needs the owner, in one page:** `PORTFOLIO/OWNER_DECISIONS.md` (keep it current). Domain/mailbox guide: `PORTFOLIO/DOMAIN_AND_EMAIL_SETUP.md`.
- Legal page drafts: `PLATFORM/app/templates/legal/` (Draft banner until `LEGAL_FINAL=1`; [bracketed] values await the owner). Buyer pack (contract + order form, DPA, security summary): `PLATFORM/buyer_pack/`. Sales tax: `PORTFOLIO/SALES_TAX_NOTE.md`. Accessibility: `PLATFORM/ACCESSIBILITY.md`. Backups: `PLATFORM/tools/backup_db.py`.
