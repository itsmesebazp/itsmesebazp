# What needs you (as of 2027-01-02)

The platform is live (learn.equalityconsultation.com: AI Literacy for Teams, AI at Work, Running AI Governance), checkout and email work, and training outreach restarts **Mon Jan 4** at 100 emails a day from training@ (DKIM/SPF/DMARC passing). This page lists only what still needs you. Full history: `../CLAUDE.md` decision log; to-do detail: `CHECKLIST.md`.

## 1. Before or around Jan 4
| # | What | How |
|---|---|---|
| A1 | **Create free seats when the daily run says "SEAT NEEDED"** (you get a phone notification) | learn.equalityconsultation.com/owner → Create company "<Company> (review)", their address as admin, 1 seat, the course they asked about. Then tell any session "seat done for <Company>" and it sends reply R1 |
| A2 | **Display name** on the mailbox still shows your personal name | Gmail (Sebastian@mail.equalityconsultation.com) → Settings → Accounts → "Send mail as" → edit training@ → name "Equality Consultation" |
| A3 | **Google Workspace billing**: if it's a free trial, add a payment method before it ends, or the mailbox stops mid-campaign | Google Admin console → Billing (trial length UNVERIFIED; check there) |
| A5 | **Run the main-site sync** (`tools/sync.py`, then `deploy.bat` in your Website folder) | equalityconsultation.com/training still shows AI at Work at $129 (now $49 / $39 / $29) and "Enquire" for 1–4 seats of Running AI Governance (now $595 online) |
| A4 | **AI business session is waiting on you**: "Have you approved the access in Google?" | Open the "ai businesses" session and answer; it then confirms Autopilot (100 a day from Jan 11) and its list clean-up |

## 2. Open decisions (just tell Claude)
| # | Decision | Notes |
|---|---|---|
| D1 / D4 | **Course and brand name checks** (15-minute USPTO search) | `TRADEMARK_CHECK.md` §3 |
| G1 | **Google Search Console** (approved 2027-01-02) | search.google.com/search-console, signed in as the Workspace account → Add property → **URL prefix** `https://learn.equalityconsultation.com/` → choose **DNS record** (or "Domain name provider") and paste the `google-site-verification=…` value to any Claude session: it adds the TXT in Cloudflare, you click Verify, then Sitemaps → `sitemap.xml` |
| G2 | **LinkedIn company page** (approved 2027-01-02) | linkedin.com → For Business → Create a Company Page; name, tagline, About and website from `01_…/sales/GROWTH_PROPOSALS.md` G2; post one of the four drafts each week (say "next LinkedIn post" to any session for more) |
| G3 | **Staffing referral terms** (approved 2027-01-02) | Nothing until a staffing firm says yes; then sign `01_…/sales/REFERRAL_AGREEMENT.md` with them (draft, not legal advice) and ask your accountant about tax forms for payouts |
| D3 | **DPCert thank-you email**: draft written Dec 4, never sent | Send, edit or delete. DPCert is unaccredited; applying needs our own-domain mailbox, which now exists |
| D6 | **AI tutor on or off** (built and tested; needs an Anthropic API key) | `PLATFORM/DEPLOY.md` §8 |
| D7b | **HRCI ($525/yr) or SHRM ($500/2 yr) credit** | `01_…/reports/CE_CREDIT_OPTIONS.md` |
| D12 | **Expert review** of the courses (needed before ANAB) | `01_…/ANAB_READINESS_PACK.md` §2 |
| D16 | **California DBA** ("fictitious business name") for Equality Consultation with the SF County Clerk | Deadline UNVERIFIED; check sfgov.org |

## 3. Only you can do (no rush, in this order)
1. **ANAB quote request** (Gmail draft from Dec 4): paste into ANAB's certificate-issuer inquiry form, or call Caitlin O'Connell (202-384-0184).
2. **LLC** (on hold by your choice; selling as an individual for now): accountant call (`company/ACCOUNTANT_QUESTIONS.md`), then LLC + EIN + bank account (`LLC_FORMATION_GUIDE.md`).
3. **Insurance quotes** (E&O and cyber).
4. **Screen-reader check** (about 30 minutes, `PLATFORM/ACCESSIBILITY.md`) and a look on your own phone.
5. Railway: delete the failed duplicate project `proactive-optimism`.

## 4. Running without you
| What | Status |
|---|---|
| Daily outreach (routine `trig_01QCopdb8c6XViqdVgZjcmgf`) | Mon–Fri 10:17 AM PT from Jan 4; 100 new emails a day from a 755-row queue; F1 follow-ups Jan 4; answers replies with approved R3/R4/R5; stops for the day above ~3% bounces |
| Lead top-up session | Finding ~500 more companies so sending continues past about Jan 13 |
| AI business Autopilot | 100 a day from Mon Jan 11 (your decision), same list rules |

## 5. Waiting on others
| Who | Status |
|---|---|
| PECB (Albert) | Paused until Level 1 sells; pause note sent Dec 21; PECB closed Dec 25 – Jan 10 |
| IAPP | Voucher questions sent Dec 6; no reply |
| BICSI | On hold until business 01 sells |
| AMPP | Declined Dec 7; coatings course paused |
| Colorado (X.AI v. Weiser) | AG rules final, effective Jan 14, 2027; court stay still in place; docket re-check late Jan |

## 6. Deliberately not started (your earlier decisions)
- Enterprise items (SCORM, SSO, volume terms): after first revenue.
- Pitch deck: only after a prospect replies positively.
- Business 03 and #04+: after business 01's first sale (one business at a time).
