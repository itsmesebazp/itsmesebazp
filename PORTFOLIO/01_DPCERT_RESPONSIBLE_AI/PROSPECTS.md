# First prospect list and email drafts (AI Governance program)

**Prepared:** 2026-12-04. **Status: research only. Nothing has been sent.** Each email needs the owner's go-ahead for that specific email (standing rule), and none can go out before we have:
1. a **postal address** in the footer (CAN-SPAM; `POSTAL_ADDRESS`),
2. the **own-domain mailbox** (sending from Gmail to companies looks weak and isn't set up for opt-outs),
3. a way to honour opt-outs within 10 business days (suppression list in `13_`).

Rules used (from `11_CUSTOMER_ACQUISITION.md` §2 and §5): public business signals only; **no guessed personal emails, no scraped profiles, no purchased lists**; contact through a role mailbox, the company's contact form, or a named person's *published* business address. No texts or calls (TCPA).

## 1. Why these accounts
Two signals that are public and checkable:

**Signal A: the company announced ISO/IEC 42001 certification.** A certified AI management system needs (clause 7.2–7.3) competent staff and AI awareness across the organisation, plus internal auditors (clause 9.2). That is a direct need for our Practitioner seats and, later, the 42001 implementation track. They already spend on AI governance.

**Signal B: the company publishes an NYC Local Law 144 bias-audit summary.** That means it uses an automated employment decision tool and has a compliance owner for it. Our course covers LL144, Colorado and the EU AI Act.

**Fit warning.** Our beachhead in `11_` is mid-market (100–1,999 employees). Several companies below are larger. Headcounts are **UNVERIFIED**: check on the company's site or LinkedIn company page before outreach and drop any that are far outside the range, or keep them only for the partnership route.

## 2. Accounts
| # | Company | Signal (source, date) | Likely buyer role | Angle | Size check |
|---|---|---|---|---|---|
| 1 | Seeq (industrial analytics) | A: 42001 certified, effective 9 Nov 2026, CB A-LIGN; covers internal AI use too [prnewswire, 3 Dec 2026] | Head of Compliance / Security & Trust | Staff awareness evidence for the surveillance audit; internal auditor skills | UNVERIFIED |
| 2 | TeamViewer | A: 42001 certified, CB A-LIGN [prnewswire, 30 Nov 2026] | Governance, Risk & Compliance lead | Same; EU company, so EU AI Act Art. 4 AI literacy applies | Likely >2,000: partnership/enterprise only |
| 3 | Coveo | A: 42001 certified, CB Schellman [stockhouse/PR, 10 Nov 2026] | Trust / Compliance | Same; sells into EU | UNVERIFIED |
| 4 | Orion Innovation | A: 42001 certified [prnewswire, 8 Oct 2026] | Delivery quality / compliance | Services firm: consultants need AI-governance literacy for client work | UNVERIFIED |
| 5 | Bandwidth | A: 42001 certified, products and operations worldwide [prnewswire, 20 Aug 2026] | GRC | Awareness and internal audit | UNVERIFIED |
| 6 | Greenhouse (hiring platform) | A: 42001 certified [prnewswire, 25 Feb 2026]. Hiring software, so also LL144 / Colorado relevant | Legal / Trust | **Partnership** angle too: recommend our course to its customers who use AI in hiring | UNVERIFIED |
| 7 | Pega | A: 42001 certified for Pega Cloud and GenAI [businesswire, Feb 2026] | GRC | Enterprise; partnership/referral more likely than seats | Likely >2,000 |
| 8 | Eleos (healthcare AI) | A: 42001 certified [eleos.health, 12 Nov 2025] | Compliance / Privacy | Healthcare AI: HIPAA plus AI governance | UNVERIFIED |
| 9 | HeyMarvin | A: 42001 certified; moved from NIST AI RMF to ISO [businesswire, 27 Oct 2025] | Founder / Ops | Small company: may buy 5–10 seats | UNVERIFIED |
| 10 | SOCi | A: 42001 certified [prnewswire, 23 Jan 2025] | Compliance | First renewal cycle due around 2027–28; awareness evidence | UNVERIFIED |
| 11 | Seismic | A: 42001 certified; sells to financial services, life sciences, insurance [press release, 22 Jul 2025] | Trust / Compliance | Their customers are regulated: staff fluency matters in sales | UNVERIFIED |
| 12 | Harver (assessments) | B: LL144 public audit summary by BABL AI, dated 17 Jul 2025 (hosted on a client's site, sc.com) | Legal / People Science | **Partnership:** their clients need hiring-AI compliance training | UNVERIFIED |
| 13 | Gem (recruiting software) | B: LL144 audit of "AI Ranking" by BABL AI, 12 Nov 2024 (hosted on a client's site) | Legal / Product compliance | Partnership, as #12 | UNVERIFIED |
| 14 | Cornerstone OnDemand | A: 42001 certified [press release, 6 Jan 2025]. Learning platform | Partnerships | **Content partnership**: list our course in their marketplace (to research) | Large: partnership only |

Not included: AI labs and very large employers (e.g. companies hosting vendor audit summaries, like Pfizer, Okta and Standard Chartered). They are poor first customers for a new provider.

**Before any outreach, per account:** (1) open the press release and confirm the date and wording; (2) check headcount; (3) find a role mailbox or contact form on the company's own site, and record the URL; (4) score with `tools/lead_scoring.py`; (5) log it in the CRM sheet. Everything here is from a 2026-12-04 web search and is **UNVERIFIED until step 1 is done**.

## 3. Email drafts (not sent; owner approves each one)
Claims check: Certificate of Completion only; no "certified", "accredited" or partner wording about our course; no PECB mention until an agreement is signed.

### Draft A: companies with a new 42001 certificate (accounts 1–5, 8–11)
**Subject:** AI awareness evidence for your 42001 surveillance audit

Hi {first name or "there"},

Congratulations on {Company}'s ISO/IEC 42001 certificate ({month year}).

At the first surveillance audit, auditors usually ask how you show that people working on or with AI are competent and aware (clauses 7.2 and 7.3). We run a self-paced online course, *AI Governance Practitioner*, that teams finish in about {hours} hours. It covers the EU AI Act, US state rules (NYC, Colorado, Texas), ISO/IEC 42001 and NIST AI RMF. Each learner gets a Certificate of Completion with a public verification link, and you get a completion report you can file as evidence.

Would a free seat for you to review the course be useful? If it's not relevant, just say so and I won't follow up.

{Name}
Equality Consultation · {postal address}
Reply "no thanks" or use this link to stop emails: {opt-out link}

### Draft B: hiring-AI vendors, partnership (accounts 6, 12, 13)
**Subject:** Training for your customers on AI-in-hiring rules

Hi {first name or "there"},

I saw {Company}'s published bias-audit summary under NYC Local Law 144. Your customers face the same rules, plus Colorado's AI Act and the EU AI Act for high-risk hiring tools.

We run a self-paced course for HR and compliance teams on these rules, with a Certificate of Completion per learner. Would you be open to a 20-minute call about a referral arrangement, so your customers have somewhere to send their teams? No cost to you.

If it's not a fit, just say so and I won't follow up.

{Name}
Equality Consultation · {postal address}
Reply "no thanks" or use this link to stop emails: {opt-out link}

### Follow-up (once, 7 days later, only if no reply)
**Subject:** Re: {original subject}

Hi {first name}, a quick nudge in case this got buried. Happy to send a free review seat. If now isn't the time, no reply needed and I won't write again.

## 4. Sources (search 2026-12-04; verify before use)
- Seeq: https://www.prnewswire.com/news-releases/seeq-achieves-isoiec-42001-certification-for-ai-management-system-302956903.html
- TeamViewer: https://www.prnewswire.com/news-releases/teamviewer-achieves-isoiec-42001-certification-reinforcing-its-commitment-to-responsible-ai-governance-302951136.html
- Coveo: https://stockhouse.com/news/press-releases/2026/11/10/coveo-achieves-iso-iec-42001-certification-reinforcing-its-commitment-to
- Orion Innovation: https://www.prnewswire.com/news-releases/orion-innovation-achieves-isoiec-42001-certification-302902037.html
- Bandwidth: https://www.prnewswire.com/news-releases/bandwidth-achieves-isoiec-42001-certification-for-ai-management-system-reinforcing-leadership-in-trusted-ai-infrastructure-302855868.html
- Greenhouse: https://www.prnewswire.com/news-releases/greenhouse-achieves-isoiec-42001-certification-for-responsible-ai-governance-302696433.html
- Pega: https://www.businesswire.com/news/home/20260203185475/en/
- Eleos: https://eleos.health/press-releases/eleos-earns-iso-42001-certification/
- HeyMarvin: https://www.businesswire.com/news/home/20251027283599/en/
- SOCi: https://www.prnewswire.com/news-releases/soci-achieves-prestigious-iso-42001-certification-for-ethical-ai-practices-302358742.html
- Seismic: https://www.seismic.com/newsroom/press-releases/seismic-earns-iso-42001-certification-leading-the-way-in-trusted-enterprise-ai/
- Cornerstone: https://www.cornerstoneondemand.com/company/news-room/press-releases/cornerstone-announces-iso42001-certification-the-global-standard-for-responsible-ai/
- Harver LL144 summary: https://www.sc.com/en/uploads/sites/66/content/docs/Harver_SSP_Public-Summary-2.pdf
- Gem LL144 audit: https://talent.okta.com/rs/987-NDK-658/images/gem-independent-bias-audit.pdf
- LL144 rule that the summary must be published: https://www.nyc.gov/assets/dca/downloads/pdf/about/DCWP-AEDT-FAQ.pdf
