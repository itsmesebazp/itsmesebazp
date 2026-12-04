# Master checklist

**Updated:** 2026-12-03 · Read with `/CLAUDE.md`. Tick items here as they are done, with the date. ☑ done · ◐ AI part done, owner part open · ☐ open.
**Who:** **Owner** = only you can do it (payment, signature, approval, identity). **AI** = Claude can do it. **Both** = AI prepares, you approve.

## A. Business foundation (these unblock almost everything)
| ☐ | Item | Who | Unblocks |
|---|---|---|---|
| ☐ | Form the company (LLC or similar) and get the registration certificate | Owner | PECB reseller agreement, Stripe, contracts |
| ☐ | Get an EIN (US tax ID) and open a business bank account | Owner | Stripe payouts, invoicing |
| ☐ | Buy **equalityconsultation.com** (check the trademark first, item B1) | Owner | DPCert application, professional email, site launch |
| ☐ | Set up a mailbox on the domain (e.g. Google Workspace) | Owner (AI can guide) | DPCert; email deliverability |
| ☐ | A business postal address (virtual mailbox is fine) | Owner | Legally required in every marketing email (CAN-SPAM) |
| ☐ | Professional liability (E&O) and cyber insurance quotes | Owner | Corporate buyers often require them |
| ☐ | Have a lawyer review the PECB Reseller Agreement before signing | Owner | Signing PECB |
| ◐ | Sales tax on online courses: check your state's rules (some states tax digital courses). **AI research done 2026-12-03: `SALES_TAX_NOTE.md`.** Owner: confirm with an accountant once the home state is chosen; decide on Stripe Tax | Both | Pricing and checkout |

## B. Brand and website
| ☐ | Item | Who |
|---|---|---|
| ☐ | B1. Trademark search for "Equality Consultation", and test the name on 2–3 buyers (risk: it may read as diversity/inclusion consulting) | Both |
| ◐ | Terms of service, privacy policy, refund & cancellation policy pages. **Drafted 2026-12-03** at `/legal/terms`, `/legal/privacy`, `/legal/refunds` (show a Draft banner). Owner confirmed 2026-12-04: 14-day refund (≤ 2 modules), 2-year retention. Still open: legal name and state (after forming the company), lawyer review, then set `LEGAL_FINAL=1` | AI drafts, owner approves |
| ◐ | Access period and price stated on every course page. **Done 2026-12-03** ("Enrol any time · 12 months access", price, refund link). 12 months confirmed by owner 2026-12-04 | AI |
| ◐ | Accessibility check (WCAG 2.1 AA). **Automated pass done 2026-12-03: 0 violations** after 1 fix (`PLATFORM/ACCESSIBILITY.md`). Manual keyboard/screen-reader pass still to do before launch | AI |
| ☑ | "Report an error" link on lessons (2026-12-03) | AI |

## C. Platform and launch
| ☐ | Item | Who |
|---|---|---|
| ☐ | Approve hosting: Cloudflare (domain, DNS, main site) and Railway (app); add keys through the secure credential form | Owner |
| ☐ | Deploy the app and main site (`PLATFORM/DEPLOY.md`); smoke-test | AI, after approval |
| ☐ | Transactional email provider for login links and invites | Both |
| ☐ | Stripe checkout for individuals; invoices for companies | AI builds, owner connects Stripe |
| ☐ | **Built-in PECB exam step**: "Take your PECB exam" at the end of the course, wired to whatever PECB allows (vouchers / dashboard / link) | AI, after the PECB call |
| ☐ | Certificate fields for BICSI CECs and Event ID; content lock for recognised courses | AI (when BICSI goes ahead) |
| ◐ | **Contract for companies buying seats** (Training Services Agreement + Order Form). **v2 profit-first, with date-change rights, 2026-12-04**: `PLATFORM/buyer_pack/ENTERPRISE_AGREEMENT_TEMPLATE.md`. Owner + lawyer review, together with the DPA and Terms | AI drafts, owner approves |
| ◐ | Data processing agreement template and a one-page security summary. **Drafted 2026-12-03** in `PLATFORM/buyer_pack/`. Owner + lawyer approve; [at launch] items must be true before sending | AI drafts, owner approves |
| ◐ | Backups for the database; keep `CERT_SIGNING_KEY` safe forever. **Backup script done 2026-12-03** (`PLATFORM/tools/backup_db.py`, steps in DEPLOY.md). Owner: schedule it at deploy; store the key in a password manager | Both |

## D. Business 01: AI Governance (priority #1)
| ☐ | Item | Who |
|---|---|---|
| ◐ | PECB Zoom: **Mon Dec 8**, 11:30–14:00 ET, confirmed to Albert 2026-12-04; waiting for his invite | Owner |
| ☑ | Call notes and questions for PECB: `01_…/PECB_CALL_NOTES.md` (2026-12-03) | AI (before the call) |
| ☐ | Decide: hire a trainer from PECB's network, or certify our own | Owner |
| ☐ | Consider earning the PECB ISO/IEC 42001 Lead Implementer yourself (credibility; first step to trainer) | Owner |
| ☐ | Decide whether to also offer DPCert (unaccredited, USD 1,000/yr): needs the domain email; verify the pmcert.org link before paying | Owner |
| ☑ | IAPP AIGP is **not** accredited (only CIPM, CIPP/E, CIPP/US, CIPT are), checked on iapp.org 2026-12-03 | AI |
| ☐ | Pitch deck, lightly tailored per industry. **On hold by owner decision: build only after a prospect replies positively** | AI |
| ☐ | Confirm: should the curriculum also be tailored per sector? | Owner |
| ☐ | **Demand check:** 10–20 conversations with compliance/privacy leads; first pilot company | Both (owner approves each outreach batch) |
| ◐ | Re-confirm primary sources (2026-12-04): NYC, Texas, **Colorado (signed act: effective 1 Jan 2027; enforcement on hold by federal court order, X.AI LLC v. Weiser)** and **EU AI Act dates (Commission pages)** are VERIFIED-PRIMARY. ISO/IEC 42005/42006 published 2025 (secondary from iso.org listing). Before launch: check the X.AI v. Weiser case status | AI |
| ☐ | Expert review before charging corporate customers at scale (currently waived) | Owner decides |

## E. Business 02: AMPP Coatings
| ☐ | Item | Who |
|---|---|---|
| ☐ | AMPP reply (check 2026-12-10) and next steps. **Ticket closed 2026-12-04 with no answer; follow-up sent 2026-12-04.** | AI checks, owner decides |
| ☑ | VERIFY questions: all 7 (not 9) confirmed against secondary sources; one source corrected (2026-12-03) | AI |
| ☑ | Grow the bank to 20 questions per module: 160 items (2026-12-03) | AI |
| ☐ | Demand check: 25 waitlist sign-ups or 3 employer "yes" replies | Both |
| ☐ | Expert review (senior AMPP inspector) before scaling (waived for pilot) | Owner decides |

## F. Business 03: BICSI
| ☐ | Item | Who |
|---|---|---|
| ☑ | Fee-schedule email: **hold** (owner, 2026-12-04); stays in Gmail drafts | Owner |
| ☐ | **Choose the pilot courses** (candidates in `03_BICSI_ICT/07_CURRICULUM.md`) | Owner |
| ☐ | Build the chosen courses; prepare the BICSI application pack | AI |
| ☐ | Approve and pay the BICSI applications | Owner |

## G. Later
- ANAB accreditation of our own certificate program (ASTM E2659). **Researched 2026-12-03** (01's 04_ and S60): FA 7304 form, E2659-24, 3–12 months, 5-year accreditation, time-based billing. Fee amounts unpublished: ask ANAB for a quote when ready.
- Businesses #04 onwards (ASTM next), one at a time, after 01 has a first sale.
- Scheduled reminder: an earlier check on DPCert/PECB replies fires around 2026-12-06 (the replies already arrived).
