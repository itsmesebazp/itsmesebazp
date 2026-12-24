# What needs you (as of 2026-12-11)

Everything Claude could do without you is done. This is the full list of what's left, in the order that unblocks the most. Details live in `CHECKLIST.md`.

## 1. Quick decisions (minutes each; just tell Claude)
| # | Decision | Options / Claude's suggestion | Where it's explained |
|---|---|---|---|
| D1 | **Course name: DONE 2026-12-04, "Running AI Governance"** (USPTO check still to do). "AI Governance Practitioner" is used by at least 5 others, one with a pending trademark | Rename before launch. Candidates: *AI Governance in Practice*, *Running AI Governance*, *AI Governance Operations*, *Applied AI Governance* | `TRADEMARK_CHECK.md` §5 |
| D2 | **Single-seat price: DONE 2026-12-11, $595** (course page updated) | — | `01_…/reports/AI governance training seat pricing.md` |
| D3 | **DPCert thank-you email**: draft is in Gmail (not sent) | Send it, edit it, or delete it | Gmail drafts |
| D4 | **Brand name** (2026-12-04: owner chose Equality Consultation as the family name for all courses; USPTO check still needed) "Equality Consultation" may read as DEI consulting | Keep it as the company name and sell under the course name, or choose a new brand before buying the domain | `TRADEMARK_CHECK.md` §2 |
| D5 | **Outreach**: approve the first batch (Greenhouse, Harver, Gem, then Coveo, Bandwidth, Seeq, Eleos) | Possible only once the mailbox and postal address exist | `01_…/PROSPECTS.md` |
| D6 | **AI tutor on or off.** Built and tested; answers only from the course, labelled official / course / recommendation / interpretation | Leave off for the pilot (no API cost), or add an Anthropic API key and turn it on | `PLATFORM/DEPLOY.md` §8 |
| D7 | **Continuing-education credit** (researched 2026-12-06; **(a) approved and done 2026-12-06**: hours on the certificate, FAQ, sales sheet, Draft C). IAPP and ISACA holders can self-report our course for free; ISACA needs the hours printed on the certificate | (a) OK to print "about 8 hours" on the certificate and add the self-report wording to the site? (b) Pursue HRCI ($525/yr) after the LLC, and SHRM ($500/2 yr) once the company is 1 year old? | `01_…/reports/CE_CREDIT_OPTIONS.md` |
| D8 | **Contact data: DONE 2026-12-11**: manual for 2 weeks, then 1 month of Apollo Basic (monthly; owner buys) | — | `01_…/data/leads/README.md` |
| D9 | **New York City: DONE 2026-12-11, yes** (fourth Level 1 market) | — | `01_…/PROSPECTS.md` §3 |
| D10 | **Old platform marketing pages: DONE 2026-12-11, dropped** | — | `PLATFORM/DEPLOY.md` §3 |
| D11 | **Level 1 on the main site:** set its status in `Website/tools/site.config.json` (otherwise it shows "Coming soon") | Set to Pilot or leave | main-site project |
| D12 | **Expert review** before ANAB: the biggest accreditation gap is subject-matter-expert sign-off of the courses | Who and when (paid or not) | `01_…/ANAB_READINESS_PACK.md` §2 |
| D13 | **Coatings course (business 02): DONE 2026-12-11, paused** (status "Coming soon", no checkout; course kept intact) | — | `02_…/04_AUTHORIZATION_AND_ACCREDITATION.md` §1, §5 |
| D14 | **AI at Work: DONE 2026-12-20.** Name "AI at Work", $129 / $99 (5–24) / $79 (25+), live at learn.…/ai-at-work | — | `01_…/ai_at_work/` |
| D15 | ~~**AI at Work on the main website**~~ **DONE 2026-12-20** (owner ran sync + deploy; VERIFIED live: home page and /training list AI at Work, link to learn.equalityconsultation.com/ai-at-work) | On your computer, in the main-site `Website` folder: (1) update your local copy of this repo to branch `claude/cool-archimedes-ef3kow`; (2) run `tools/sync.py`; (3) in `tools/site.config.json` set `ai-at-work` to live, like Level 1 (otherwise it shows "Coming soon"); (4) check the AI at Work page locally, then run `deploy.bat`. Or open Claude Code on that computer in that folder and say: "Pull the itsmesebazp repo branch claude/cool-archimedes-ef3kow, run tools/sync.py so the new program ai-at-work (AI at Work) appears, set its status to live in tools/site.config.json, show me the page, and deploy with deploy.bat after I say yes." | main-site project |

## 2. Things only you can do (in this order)
0. **Stripe activation** (account exists, payments off): paste the answers in `PLATFORM/STRIPE_ACTIVATION.md`. **Email forwarding: verified working 2026-12-11** (all five addresses). Still to do: Gmail "Send mail as" training@ (`DOMAIN_AND_EMAIL_SETUP.md`).
1. **PECB: paused until Level 1 sells** (your decision, Dec 20; the Dec 19 call did not happen). Nothing to do now.
2. **15-minute USPTO search** (`TRADEMARK_CHECK.md` §3), then settle D1 and D4.
3. **Accountant call** (`company/ACCOUNTANT_QUESTIONS.md`), then **form the LLC + get an EIN + open a bank account** (`LLC_FORMATION_GUIDE.md`; operating agreement draft in `company/`).
4. **Domain, mailbox, postal address** (`DOMAIN_AND_EMAIL_SETUP.md`). Then tell Claude the addresses: Claude fills the sales sheet, legal pages and drafts.
5. **Lawyer**: one review covering the PECB Reseller Agreement, the company contract, DPA and the Terms/Privacy/Refund pages.
6. **Stripe account** (after the bank account), then **approve deploy** (Cloudflare + Railway, `PLATFORM/DEPLOY.md`). Keys go through the secure form, never chat.
7. **Insurance quotes** (E&O and cyber).
8. **Screen-reader check** (about 30 minutes; `PLATFORM/ACCESSIBILITY.md`) and a look on your own phone.

**Added 2026-12-04:** send the **ANAB quote request** (Gmail draft): paste it into the inquiry form on ANAB's "How to Prepare for Certificate Issuer Accreditation" page, or call Caitlin O'Connell (202-384-0184). Then pick tier names (`TRADEMARK_CHECK.md` §6).

## 3. Waiting on others (Claude watches Gmail)
| Who | Status | Claude's next check |
|---|---|---|
| PECB (Albert) | **Paused until Level 1 sells** (owner, Dec 20); Dec 19 call did not happen | Nothing until Level 1 sells; PECB is closed Dec 25 – Jan 10 |
| AMPP | **Declined Dec 7**: not taking new US partners or licensees. Our coatings course stays independent (own Certificate of Completion) | Decide whether business 02 still goes ahead as an independent course (D13) |
| BICSI | Replied Dec 4 (no fee schedule); on hold until business 01 sells | When courses are chosen |
| IAPP | AIGP voucher/integration questions sent Dec 6 (you approved) | When they reply |
| DPCert | Answered; we apply once the own-domain mailbox exists | — |
| Colorado court case (X.AI v. Weiser) | Course updated Dec 4 | Dec 17 (scheduled) |

## 4. Deliberately not started (your earlier decisions)
- Pitch deck: only after a prospect replies positively.
- Enterprise items (SCORM, SSO, volume terms): after first revenue. (Level 1 literacy was moved forward on 2026-12-06: built, price approved $129 / $99 / $79.)
- Business 03 courses and anything for #04+: after business 01's first sale (one business at a time; confirmed again 2026-12-04). BICSI pilot suggestion C1 + C2 is a candidate only.
