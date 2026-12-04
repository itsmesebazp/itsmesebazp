# Forming the company: a step-by-step guide (owner action)

**Prepared:** 2026-12-04. General information, **not legal or tax advice**: confirm the choice with an accountant before filing. Every step here is the owner's (forming, signing and paying are owner-only).

**Why now:** almost everything waiting on us needs a registered business. PECB's Reseller Agreement asks for a business registration certificate; DPCert needs an own-domain email; Stripe, the bank account, the contract template and invoices all need a legal entity.

## 1. Which state? (decide first)
| Option | One-time state fee | Yearly state cost | Good for | Catch |
|---|---|---|---|---|
| **Your home state** | Varies by state | Varies by state | **Most one-owner online businesses.** You run it from home, so you register there anyway | Some states charge more (look up your state's fee) |
| Wyoming | **USD 100** (+ card fee online) | **USD 60** minimum annual report license tax, due on the first day of the formation anniversary month | Low cost, privacy | If you live and work in another state, you **also** register there as a "foreign LLC" and pay both states, plus a registered agent in Wyoming (about USD 25–150/yr, private providers) |
| Delaware | **USD 110** | **USD 300** annual LLC tax, due **June 1**; no annual report; late = 1.5%/month interest + loss of good standing | Venture-backed startups that want Delaware law | Same double registration as Wyoming; costs more every year. No benefit for us now |

**Recommendation (to confirm with your accountant):** form in the state where you live. Wyoming or Delaware only make sense if you live there or plan outside investors.

Sources: Wyoming Secretary of State fee schedule (sos.wyo.gov/Business/docs/BusinessFees.pdf); Delaware Code title 6 §18-1107 (annual tax, June 1); fees checked 2026-12-04 via search, so **re-check the state's own page on filing day**.

## 2. Steps, in order
| # | Step | Where | Cost | Time |
|---|---|---|---|---|
| 1 | Check the name is free in the state (and see `TRADEMARK_CHECK.md` first) | State business-entity search | Free | 10 min |
| 2 | File Articles of Organization (some states: "Certificate of Formation"). Name: e.g. "Equality Consultation LLC". Member-managed, single member | Secretary of State website | State fee | 1 hour; approval same day to a few weeks |
| 3 | Registered agent: yourself at a physical address in the state, or a paid service (keeps your home address off public records) | Same form | USD 0–150/yr | — |
| 4 | Save the **stamped Articles / certificate**. This is the "business registration certificate" PECB asks for | — | — | — |
| 5 | Get an **EIN** from the IRS (free, online, instant). Only use irs.gov; sites that charge for an EIN are middlemen | irs.gov → "Apply for an EIN online" | **Free** | 15 min |
| 6 | Sign the **operating agreement** (single-member). Banks often ask for it. **Draft ready: `company/OPERATING_AGREEMENT_TEMPLATE.md`** | Template, or lawyer | USD 0–300 | 30 min |
| 7 | Open a **business bank account** (Articles + EIN + ID) | Bank | Usually free | 1 day |
| 8 | Local or state business licence, if your city or county requires one for home-based online services | City/county site | Varies | — |
| 9 | Sales tax registration, **only if** your state taxes online courses (see `SALES_TAX_NOTE.md`) | State revenue department | Usually free | — |
| 10 | Diary the yearly report or tax date (state-specific) | Calendar | — | — |

**Not needed any more:** the FinCEN beneficial-ownership (BOI) report. Since FinCEN's interim final rule of 26 Mar 2025, companies created in the US are exempt; only foreign companies report (Federal Register 2025-05199). **Check fincen.gov on filing day**: a final rule was promised and could change this.

## 3. What each step unlocks
| Done | Unlocks |
|---|---|
| Articles filed | PECB Reseller Agreement (with a lawyer's read first), business name on contracts and certificates |
| EIN + bank account | Stripe account and payouts (online checkout is built, `PLATFORM/DEPLOY.md` §5), invoices |
| Domain bought (separate, after `TRADEMARK_CHECK.md`) | Own-domain email → DPCert application, outreach (`01_…/PROSPECTS.md`) |
| Business postal address (registered agent or virtual mailbox; not your home) | CAN-SPAM footer for outreach, `POSTAL_ADDRESS` on the platform |

## 4. Things to ask the accountant (15-minute call)
Full one-page brief with 13 questions and an answers column: **`company/ACCOUNTANT_QUESTIONS.md`**. The short version:
1. Home state LLC vs other: any reason not to form at home?
2. Single-member LLC taxed as a sole proprietorship (default) for now, or S-corp election later (usually only worth it at higher profit)?
3. Does my state tax online training sold to businesses? (feeds `SALES_TAX_NOTE.md`)
4. Quarterly estimated tax payments: when to start.
5. Is general or professional liability (E&O) insurance worth it for training, given the contract's liability cap?
