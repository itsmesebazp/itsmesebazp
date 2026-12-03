# Master checklist

**Updated:** 2026-12-03 · Read with `/CLAUDE.md`. Tick items here as they are done, with the date.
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
| ☐ | Sales tax on online courses: check your state's rules (some states tax digital courses) | Both | Pricing and checkout |

## B. Brand and website
| ☐ | Item | Who |
|---|---|---|
| ☐ | B1. Trademark search for "Equality Consultation", and test the name on 2–3 buyers (risk: it may read as diversity/inclusion consulting) | Both |
| ☐ | Terms of service, privacy policy, refund & cancellation policy pages (DPCert requires published refund terms) | AI drafts, owner approves |
| ☐ | Access period and price stated on every course page (DPCert requirement) | AI |
| ☐ | Accessibility check (WCAG 2.1 AA) of the site and app | AI |
| ☐ | "Report an error" link on lessons | AI |

## C. Platform and launch
| ☐ | Item | Who |
|---|---|---|
| ☐ | Approve hosting: Cloudflare (domain, DNS, main site) and Railway (app); add keys through the secure credential form | Owner |
| ☐ | Deploy the app and main site (`PLATFORM/DEPLOY.md`); smoke-test | AI, after approval |
| ☐ | Transactional email provider for login links and invites | Both |
| ☐ | Stripe checkout for individuals; invoices for companies | AI builds, owner connects Stripe |
| ☐ | **Built-in PECB exam step**: "Take your PECB exam" at the end of the course, wired to whatever PECB allows (vouchers / dashboard / link) | AI, after the PECB call |
| ☐ | Certificate fields for BICSI CECs and Event ID; content lock for recognised courses | AI (when BICSI goes ahead) |
| ☐ | Data processing agreement template and a one-page security summary for corporate buyers | AI drafts, owner approves |
| ☐ | Backups for the database; keep `CERT_SIGNING_KEY` safe forever | Both |

## D. Business 01: AI Governance (priority #1)
| ☐ | Item | Who |
|---|---|---|
| ☐ | Accept the PECB Zoom (Dec 8–10, 11:30–14:00 ET) | Owner |
| ☐ | Call notes and questions for PECB | AI (before the call) |
| ☐ | Decide: hire a trainer from PECB's network, or certify our own | Owner |
| ☐ | Consider earning the PECB ISO/IEC 42001 Lead Implementer yourself (credibility; first step to trainer) | Owner |
| ☐ | Decide whether to also offer DPCert (unaccredited, USD 1,000/yr): needs the domain email; verify the pmcert.org link before paying | Owner |
| ☐ | Confirm whether IAPP AIGP is accredited before mentioning it | AI |
| ☐ | Pitch deck, lightly tailored per industry | AI |
| ☐ | Confirm: should the curriculum also be tailored per sector? | Owner |
| ☐ | **Demand check:** 10–20 conversations with compliance/privacy leads; first pilot company | Both (owner approves each outreach batch) |
| ☐ | Re-confirm the primary sources flagged VERIFIED-SECONDARY (EUR-Lex, NYC code, Colorado bill text) | AI |
| ☐ | Expert review before charging corporate customers at scale (currently waived) | Owner decides |

## E. Business 02: AMPP Coatings
| ☐ | Item | Who |
|---|---|---|
| ☐ | AMPP reply (check 2026-12-10) and next steps | AI checks, owner decides |
| ☐ | Fix or confirm the 9 "VERIFY" questions (standard numbers) | AI |
| ☐ | Grow the bank to 20 questions per module | AI |
| ☐ | Demand check: 25 waitlist sign-ups or 3 employer "yes" replies | Both |
| ☐ | Expert review (senior AMPP inspector) before scaling (waived for pilot) | Owner decides |

## F. Business 03: BICSI
| ☐ | Item | Who |
|---|---|---|
| ☐ | Send or hold the fee-schedule email (in Gmail drafts) | Owner |
| ☐ | **Choose the pilot courses** (candidates in `03_BICSI_ICT/07_CURRICULUM.md`) | Owner |
| ☐ | Build the chosen courses; prepare the BICSI application pack | AI |
| ☐ | Approve and pay the BICSI applications | Owner |

## G. Later
- ANAB accreditation of our own certificate program (ASTM E2659): research cost and timeline.
- Businesses #04 onwards (ASTM next), one at a time, after 01 has a first sale.
- Scheduled reminder: an earlier check on DPCert/PECB replies fires around 2026-12-06 (the replies already arrived).
