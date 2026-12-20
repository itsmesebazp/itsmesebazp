# Master checklist

**Updated:** 2026-12-04 (evening) · Read with `/CLAUDE.md`. ☑ done · ◐ AI part done, owner part open · ☐ open.
**Who:** **Owner** = only you can do it (payment, signature, approval, identity). **AI** = Claude can do it. **Both** = AI prepares, you approve.
**Focus:** business 01 (AI Governance) to first sale. Everything else waits (owner, 2026-12-04).

## Next up
**Owner, in this order**
1. PECB: **paused until Level 1 sells** (owner, 2026-12-20; Dec 8 and Dec 19 calls did not happen). Notes kept in `01_…/PECB_CALL_NOTES.md` for later.
2. 15-minute USPTO search for **"Equality Consultation"** and **"Running AI Governance"** (`TRADEMARK_CHECK.md` §3).
3. Send the **ANAB quote request** (Gmail draft) through ANAB's inquiry form, or call Caitlin O'Connell, 202-384-0184.
4. ~~Decide the individual price~~ **Done 2026-12-11: $595.**
5. Accountant call → form the LLC → EIN → bank account.
6. Domain, mailbox, postal address. These unblock outreach (D5), DPCert and the site launch.

**AI can do next (say go)**
- ☑ ANAB (ASTM E2659) readiness pack done 2026-12-06: `01_…/ANAB_READINESS_PACK.md` (evidence map + 7 gaps; biggest: expert sign-off and a pass-standard study).
- ☑ Official ISO pages for ISO/IEC 42005 and 42006 recorded (S18, 2026-12-06).
- Bring the coatings program page wording in line with the new site copy.

## Launch tests
| ☐ | Item | Who |
|---|---|---|
| ☑ | Pilot end-to-end run on all 3 real programs (`PLATFORM/tools/pilot_e2e.py`, 30/30 on 2026-12-06): pass flow, certificate + verify, course length, report wording, failed-gate block, tampered-record check. Fix: verify page no longer shows details of an altered record | AI |
| ☐ | Refund flow and unsubscribe timing: test after Stripe and email are connected | AI, after go-live setup |

## Outreach lists
| ☐ | Item | Who |
|---|---|---|
| ◐ | Volume lead lists built 2026-12-06 (`01_…/data/leads/`: 2,064 + 333 + 71). Next: confirm signals and fill contact routes per batch | AI |
| ☐ | Contact-data tool for named contacts (Apollo, ZoomInfo or similar; paid) or company contact pages only | Owner |

## A. Business foundation (unblocks almost everything)
| ☐ | Item | Who | Unblocks |
|---|---|---|---|
| ☐ | Form the company (LLC). Guide: `LLC_FORMATION_GUIDE.md`; operating agreement draft and accountant brief in `company/` | Owner | PECB agreement, Stripe, contracts |
| ☐ | EIN and a business bank account | Owner | Stripe payouts, invoicing |
| ☐ | Buy **equalityconsultation.com** (after the USPTO search) | Owner | DPCert, professional email, site launch |
| ☐ | Mailbox on the domain. Guide: `DOMAIN_AND_EMAIL_SETUP.md` | Owner (AI guides) | DPCert, deliverability |
| ☐ | Business postal address (virtual mailbox is fine) | Owner | Required in marketing email (CAN-SPAM) |
| ☐ | E&O and cyber insurance quotes | Owner | Corporate buyers ask for them |
| ☐ | Lawyer: PECB agreement, company contract, DPA, Terms/Privacy/Refund pages (one review) | Owner | Signing, `LEGAL_FINAL=1` |
| ◐ | Sales tax: research done (`SALES_TAX_NOTE.md`). Owner: confirm with the accountant; decide on Stripe Tax | Both | Checkout |

## B. Brand and website
| ☐ | Item | Who |
|---|---|---|
| ☑ | Family name **Equality Consultation** with tagline **"Compliance and technical training"** (owner, 2026-12-04). On the site, sales sheet and quotes | AI |
| ☑ | Course names: **AI Literacy for Teams** (L1), **Running AI Governance** (L2, renamed everywhere), **AI Governance Exam Readiness** (L3) (owner, 2026-12-04) | AI |
| ☐ | USPTO search for the brand and the course name; then buy the domain. Web screening done (`TRADEMARK_CHECK.md`) | Owner |
| ☑ | Website wording rewritten for buyers (home + AI course page); unsupported claims removed (2026-12-04) | AI |
| ◐ | Legal pages drafted (`/legal/terms`, `/legal/privacy`, `/legal/refunds`), owner policies in. Open: legal name and state, lawyer review, `LEGAL_FINAL=1` | Both |
| ◐ | Accessibility: automated, keyboard and reflow checks pass. Left: 30-minute screen-reader pass and a real phone (`PLATFORM/ACCESSIBILITY.md`) | Owner |

## C. Platform and launch
| ☐ | Item | Who |
|---|---|---|
| ☐ | Approve hosting (Cloudflare + Railway); keys through the secure form | Owner |
| ☐ | Deploy the **platform only, on `learn.equalityconsultation.com`** (`PLATFORM/DEPLOY.md`), smoke-test; schedule backups and daily reminders. The main site is a separate project (owner, 2026-12-06) | AI, after approval |
| ☐ | Old platform marketing pages (`PLATFORM/site`): give them another address or drop them | Owner |
| ◐ | Email sending (Resend/Postmark) supported; setup in `DOMAIN_AND_EMAIL_SETUP.md` §4 | Both |
| ◐ | Stripe checkout built and off. Owner: Stripe account after the bank, keys on Railway | Both |
| ◐ | PECB exam step pre-built and off; set after the call | AI, after the call |
| ◐ | Company contract, DPA, security summary drafted (`PLATFORM/buyer_pack/`); lawyer review | Both |
| ☐ | AI tutor: on or off? Needs an Anthropic API key (`DEPLOY.md` §8) | Owner |
| ☑ | Tutor improvement loop (Harness²-style): fixed 50-question set, keep-only-winners rule, lesson log, free retrieval search run (`PLATFORM/tutor_harness/`) | AI |
| ☐ | Paid tutor rounds (`tools/tutor_harness.py loop --spend`, about USD 1.50–3 per round, UNVERIFIED): spending approved 2026-12-06; owner adds `ANTHROPIC_API_KEY` as an environment variable in the cloud environment settings (the secure form can't store Claude API keys), then a new session runs `tools/tutor_harness.py loop --rounds 3 --spend` | Owner |
| ☐ | Keep `CERT_SIGNING_KEY` in a password manager at deploy | Owner |

## D. Business 01: AI Governance (priority)
| ☐ | Item | Who |
|---|---|---|
| ⏸ | PECB: **paused until Level 1 sells** (owner, 2026-12-20). Reseller Agreement and exam step wait | Owner |
| ☐ | Decide: trainer from PECB's network or certify our own; consider the 42001 Lead Implementer yourself | Owner |
| ☐ | Decide on DPCert (unaccredited, USD 1,000/yr; thank-you draft in Gmail) | Owner |
| ☑ | Individual price: **$595** (2026-12-11) | Owner |
| ☐ | **Demand check / first sale:** 11 accounts scored, drafts ready (`01_…/PROSPECTS.md`). Blocked on postal address and own-domain mailbox; owner approves each batch | Both |
| ◐ | Pitch deck: sample built at owner request (HR tech, 11 slides). Prospect-specific versions after a positive reply | AI |
| ◐ | **Continuing-education credit** researched (`01_…/reports/CE_CREDIT_OPTIONS.md`): IAPP + ISACA self-report free now (certificate must show hours); HRCI $525 after the LLC; SHRM $500 once the company is 1 year old. Certificate hours line, FAQ, sales-sheet line and ISACA email Draft C **done 2026-12-06** (owner go). Owner: decide on HRCI and SHRM later | Both |
| ☐ | Confirm: sector add-on modules (lending, insurance, health law)? Candidate only | Owner |
| ◐ | **Level 1 (AI Literacy for Teams): built 2026-12-06, quality pass done** (`01_…/level1/`: 4 modules, 64 questions, about 2 hours, two worksheets). **Price approved 2026-12-06: $129 list, $99 (5–24), $79 (25+)**; on the site as Pilot (checkout off until Stripe and go-live). Owner: review the lessons when convenient. Illinois IDHR notice rules (proposed May 2026) to recheck before launch. HRCI pre-approval after the LLC ($525, owner pays) | Both |
| ◐ | **AI at Work (second Level 1, every employee): built 2026-12-20 on branch `claude/ai-at-work-course`** (`01_…/ai_at_work/`, slug `ai-at-work`: 4 modules, 64 questions, about 2 hours, two worksheets; sources S77–S82; screenshots in `ai_at_work/review/`). Status **coming-soon** (no Buy button, checkout refused). Owner to decide: **name** ("AI at Work", candidate), **price** (candidate $129 / $99 / $79, same as Level 1), **going live** (merge into `claude/cool-archimedes-ef3kow`, then status → live). Before live: read Moffatt v. Air Canada (S82) on the tribunal site | Owner |
| ☐ | Level 3 (Exam Readiness): named, not built; after first revenue | Owner decides when |
| ◐ | **ANAB price request:** owner approved sending. No email address exists, so paste the Gmail draft into ANAB's web form or phone 202-384-0184 | Owner |
| ◐ | **IAPP:** AIGP voucher and integration questions **sent 2026-12-06** to fulfillment@iapp.org (owner approved). Waiting for a reply | IAPP |
| ◐ | Sources: Colorado docket re-check ~Dec 17 (scheduled); EU and ISO pages checked by hand monthly (`22_` RB-04a); ISO/IEC 42005/42006 official URLs still missing | AI |
| ☐ | Expert review before charging at scale (waived for now) | Owner decides |
| ☑ | Course built: 8 modules, 252 questions, practice and timed runs, study plan, diagnostic, glossary, study guide, help centre, quotes, reminders, dashboard, source watch, 12-month access (2026-12-04) | AI |
| ☑ | Seat prices: $495 (5–9), $445 (10–24), $395 (25–49), quote 50+; minimum 5 (owner, 2026-12-04) | — |

## E. Business 02: AMPP Coatings (pilot built; waits)
| ☐ | Item | Who |
|---|---|---|
| ☑ | AMPP reply: **declined 2026-12-07** (no new US partners/licensees) | Recorded (A20) |
| ☑ | Coatings course **paused** 2026-12-11 (status coming-soon; re-ask AMPP in 12 months) | Owner (D13) |
| ☐ | Demand check: waitlist built and off (`WAITLIST_ON=1`) | Both |
| ☐ | Expert review before scaling (waived for pilot) | Owner decides |

## F. Business 03: BICSI (on hold until 01 sells)
| ☐ | Item | Who |
|---|---|---|
| ☑ | BICSI **replied 2026-12-04** (Christopher Hobbs): timed agenda sets seat time; Course ID + CECs must be on the certificate; verification link and QR allowed. **Fee schedule not sent** (`03_…/21_` A02b) | — |
| ☐ | Choose pilot courses (suggested C1 + C2, candidates only); ask again for the fee schedule | Owner, after 01 sells |
| ☐ | Build courses, add Course ID + CEC fields to the certificate, prepare the portal application | AI, after that |

## G. Later
- Businesses #04 onwards (ASTM next), one at a time, after 01's first sale.
- Large-company items (SCORM, SSO, PO terms, volume tiers): after first revenue.
- ISO/IEC 17024 personnel certification: not before year 2.
