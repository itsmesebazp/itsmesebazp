# Master checklist

**Updated:** 2026-12-04 · Read with `/CLAUDE.md`. Tick items here as they are done, with the date. ☑ done · ◐ AI part done, owner part open · ☐ open.
**Who:** **Owner** = only you can do it (payment, signature, approval, identity). **AI** = Claude can do it. **Both** = AI prepares, you approve.

## A. Business foundation (these unblock almost everything)
| ☐ | Item | Who | Unblocks |
|---|---|---|---|
| ☐ | Form the company (LLC or similar) and get the registration certificate. **Step-by-step guide ready: `LLC_FORMATION_GUIDE.md`; operating agreement draft and accountant brief in `company/`** (home state recommended; EIN free at irs.gov; BOI report no longer needed for US companies) | Owner | PECB reseller agreement, Stripe, contracts |
| ☐ | Get an EIN (US tax ID) and open a business bank account | Owner | Stripe payouts, invoicing |
| ☐ | Buy **equalityconsultation.com** (check the trademark first, item B1) | Owner | DPCert application, professional email, site launch |
| ☐ | Set up a mailbox on the domain (e.g. Google Workspace). **Step-by-step guide ready: `DOMAIN_AND_EMAIL_SETUP.md`** (domain, mailbox, SPF/DKIM/DMARC, platform email via Resend) | Owner (AI can guide) | DPCert; email deliverability |
| ☐ | A business postal address (virtual mailbox is fine) | Owner | Legally required in every marketing email (CAN-SPAM) |
| ☐ | Professional liability (E&O) and cyber insurance quotes | Owner | Corporate buyers often require them |
| ☐ | Have a lawyer review the PECB Reseller Agreement before signing | Owner | Signing PECB |
| ◐ | Sales tax on online courses: check your state's rules (some states tax digital courses). **AI research done 2026-12-03: `SALES_TAX_NOTE.md`.** Owner: confirm with an accountant once the home state is chosen; decide on Stripe Tax | Both | Pricing and checkout |

## B. Brand and website
| ☐ | Item | Who |
|---|---|---|
| ◐ | B1. Trademark search for "Equality Consultation", and test the name on 2–3 buyers (risk: it may read as diversity/inclusion consulting). **Web screening done 2026-12-04 (`TRADEMARK_CHECK.md`): no exact match; similar names are all DEI consultancies.** Owner: 15-min direct USPTO search (steps in the file), then decide the name | Both |
| ◐ | Terms of service, privacy policy, refund & cancellation policy pages. **Drafted 2026-12-03** at `/legal/terms`, `/legal/privacy`, `/legal/refunds` (show a Draft banner). Owner confirmed 2026-12-04: 14-day refund (≤ 2 modules), 2-year retention. Still open: legal name and state (after forming the company), lawyer review, then set `LEGAL_FINAL=1` | AI drafts, owner approves |
| ◐ | Access period and price stated on every course page. **Done 2026-12-03** ("Enrol any time · 12 months access", price, refund link). 12 months confirmed by owner 2026-12-04 | AI |
| ◐ | Accessibility check (WCAG 2.1 AA). Automated pass 2026-12-03; **browser-driven keyboard, reflow (320 px) and phone-width checks 2026-12-04: pass after 3 fixes** (skip link, quiz focus, sidebar link names). Left for a person: screen-reader pass (~30 min), one real phone (`PLATFORM/ACCESSIBILITY.md`) | AI / owner |
| ☑ | "Report an error" link on lessons (2026-12-03) | AI |

## C. Platform and launch
| ☐ | Item | Who |
|---|---|---|
| ☐ | Approve hosting: Cloudflare (domain, DNS, main site) and Railway (app); add keys through the secure credential form | Owner |
| ☐ | Deploy the app and main site (`PLATFORM/DEPLOY.md`); smoke-test | AI, after approval |
| ◐ | Transactional email provider for login links and invites. **App supports Resend/Postmark; setup steps in `DOMAIN_AND_EMAIL_SETUP.md` §4** | Both |
| ◐ | Stripe checkout for individuals; invoices for companies. **Built and tested 2026-12-04, switched off** (`/<program>/buy`; access only after Stripe's signed webhook; Stripe sends the invoice). Owner: set the online seat price per program, create Stripe after the LLC + bank, add keys on Railway (`PLATFORM/DEPLOY.md` §5) | AI builds, owner connects Stripe |
| ◐ | **Built-in PECB exam step**: "Take your PECB exam" at the end of the course, wired to whatever PECB allows (vouchers / dashboard / link). **Pre-built and tested 2026-12-04, off** (all three modes; owner console `/owner/exams`; status in the employer report). After the call: set `external_exam` in the AI program's program.json | AI, after the PECB call |
| ☐ | Certificate fields for BICSI CECs and Event ID; content lock for recognised courses | AI (when BICSI goes ahead) |
| ◐ | **Contract for companies buying seats** (Training Services Agreement + Order Form). **v2 profit-first, with date-change rights, 2026-12-04**: `PLATFORM/buyer_pack/ENTERPRISE_AGREEMENT_TEMPLATE.md`. Owner + lawyer review, together with the DPA and Terms | AI drafts, owner approves |
| ◐ | Data processing agreement template and a one-page security summary. **Drafted 2026-12-03** in `PLATFORM/buyer_pack/`. Owner + lawyer approve; [at launch] items must be true before sending | AI drafts, owner approves |
| ◐ | Backups for the database; keep `CERT_SIGNING_KEY` safe forever. **Backup script done 2026-12-03** (`PLATFORM/tools/backup_db.py`, steps in DEPLOY.md). Owner: schedule it at deploy; store the key in a password manager | Both |

## D. Business 01: AI Governance (priority #1)
| ☐ | Item | Who |
|---|---|---|
| ◐ | PECB Zoom: **Mon Dec 8**, 11:30–14:00 ET proposed; Albert hasn't confirmed. **Follow-up sent 2026-12-04** (also offered Dec 9/10) | Owner |
| ☑ | Call notes and questions for PECB: `01_…/PECB_CALL_NOTES.md` (2026-12-03) | AI (before the call) |
| ☐ | Decide: hire a trainer from PECB's network, or certify our own | Owner |
| ☐ | Consider earning the PECB ISO/IEC 42001 Lead Implementer yourself (credibility; first step to trainer) | Owner |
| ☐ | Decide whether to also offer DPCert (unaccredited, USD 1,000/yr): needs the domain email; verify the pmcert.org link before paying | Owner |
| ☑ | IAPP AIGP is **not** accredited (only CIPM, CIPP/E, CIPP/US, CIPT are), checked on iapp.org 2026-12-03 | AI |
| ☐ | Pitch deck, lightly tailored per industry. **On hold by owner decision: build only after a prospect replies positively** | AI |
| ☐ | Confirm: should the curriculum also be tailored per sector? | Owner |
| ☐ | **Demand check:** 10–20 conversations with compliance/privacy leads; first pilot company. **11 accounts verified and scored (1 HOT: Greenhouse; 10 WARM), 3 parked, 2 email drafts ready (not sent): `01_…/PROSPECTS.md`**. Blocked on postal address and own-domain mailbox | Both (owner approves each outreach batch) |
| ◐ | Re-confirm primary sources (2026-12-04): NYC, Texas, **Colorado (signed act: effective 1 Jan 2027; enforcement on hold by stipulated stay in X.AI LLC v. Weiser; AG rules adopted 19 Nov 2026; **course fact-check done 2026-12-04, see `01_…/18_` §5; re-check docket ~17 Dec**)** and **EU AI Act dates (Commission pages)** are VERIFIED-PRIMARY. ISO/IEC 42005/42006 published 2025 (secondary from iso.org listing). Before launch: check the X.AI v. Weiser case status | AI |
| ✓ | **Demo seat + sample report (2026-12-04):** `PLATFORM/tools/demo_seat.py` (review seat, no email sent) and printable `/admin/report` for customers; sample in `01_…/sales/`. Fixed "certified" wording on home page, landing and admin dashboard (claims rule) |
| ✓ | **Seat prices confirmed (2026-12-04):** $495 (5–9 seats), $445 (10–24), $395 (25–49), quote 50+; minimum 5 seats. Done: `program.json` checkout tiers, landing page, sales sheet, `13_` price list, contract minimum USD 2,475. ☐ Still open: individual price (site shows $695), course name (a Maven course is called "AI Governance Practitioner Certification"), sheet placeholders (email, website, postal address) |
| ☐ | Expert review before charging corporate customers at scale (currently waived) | Owner decides |

| ✓ | **Handoff gap pass (2026-12-04):** practice sets, timed simulation, weak-area study plan, free diagnostic (reserved items), sourced glossary (43 terms), help centre, quote generator with owner-approval gate, reminders + monthly admin digest, acquisition dashboard, AI tutor (off). Map of all 29 handoff deliverables: `01_…/HANDOFF_DELIVERABLES.md` | AI |
| ☐ | Owner: switch on the AI tutor? Needs an Anthropic API key (billed per question) and `TUTOR_ON=1` (`PLATFORM/DEPLOY.md` §8) | Owner |
| ☐ | Schedule `tools/reminders.py --send` daily at deploy (`DEPLOY.md` §7) | AI, after deploy |
| ✓ | 12-month access enforced (2026-12-04): after it ends, lessons and quizzes close; the certificate page and verification stay open; no reminders are sent | AI |
- [x] Source watch built (`PLATFORM/tools/source_watch.py`, monthly; EUR-Lex and ISO by hand per `22_` RB-04a). Baseline 2026-12-04. ISO/IEC 42005 and 42006 still need official URLs (2026-12-04)
- [x] Printable study guide in the course (2026-12-04)

## E. Business 02: AMPP Coatings
| ☐ | Item | Who |
|---|---|---|
| ☐ | AMPP reply (check 2026-12-10) and next steps. **Ticket closed 2026-12-04 with no answer; follow-up sent 2026-12-04.** | AI checks, owner decides |
| ☑ | VERIFY questions: all 7 (not 9) confirmed against secondary sources; one source corrected (2026-12-03) | AI |
| ☑ | Grow the bank to 20 questions per module: 160 items (2026-12-03) | AI |
| ☐ | Demand check: 25 waitlist sign-ups or 3 employer "yes" replies. **Waitlist form built 2026-12-04, off** (`WAITLIST_ON=1`; consent + leave link; CSV at `/owner/waitlist.csv`) | Both |
| ☐ | Expert review (senior AMPP inspector) before scaling (waived for pilot) | Owner decides |

## F. Business 03: BICSI
| ☐ | Item | Who |
|---|---|---|
| ☑ | Fee-schedule email: owner lifted the hold; **sent 2026-12-04** (auto-reply received). Record the answers in `03_…/04_` and `21_` | Owner |
| ☐ | **Choose the pilot courses** (candidates in `03_BICSI_ICT/07_CURRICULUM.md`) | Owner |
| ☐ | Build the chosen courses; prepare the BICSI application pack | AI |
| ☐ | Approve and pay the BICSI applications | Owner |

## G. Later
- ANAB accreditation of our own certificate program (ASTM E2659). **Researched 2026-12-03** (01's 04_ and S60): FA 7304 form, E2659-24, 3–12 months, 5-year accreditation, time-based billing. Fee amounts unpublished: ask ANAB for a quote when ready.
- Businesses #04 onwards (ASTM next), one at a time, after 01 has a first sale.
- Business 03 (BICSI) course building: **on hold until 01's first sale** (owner, 2026-12-04). Then choose courses (suggested pilot C1 + C2) and apply per course via the BICSI portal.
- Scheduled reminder: an earlier check on DPCert/PECB replies fires around 2026-12-06 (the replies already arrived).
