# First prospect list and email drafts (AI Governance program)

**Prepared:** 2026-12-04. **Status: research only. Nothing has been sent.** Each email needs the owner's go-ahead for that specific email (standing rule), and none can go out before we have:
1. a **postal address** in the footer (CAN-SPAM; `POSTAL_ADDRESS`),
2. the **own-domain mailbox** (sending from Gmail to companies looks weak and isn't set up for opt-outs),
3. a way to honour opt-outs within 10 business days (suppression list in `13_`).

Rules used (from `11_CUSTOMER_ACQUISITION.md` §2 and §5): public business signals only; **no guessed personal emails, no scraped profiles, no purchased lists**; contact through a role mailbox, the company's contact form, or a named person's *published* business address. No texts or calls (TCPA).

## 1. Why these accounts
Two signals that are public and checkable:

**Signal A: the company announced ISO/IEC 42001 certification.** A certified AI management system needs (clause 7.2–7.3) competent staff and AI awareness across the organisation, plus internal auditors (clause 9.2). That is a direct need for our Running AI Governance seats and, later, the 42001 implementation track. They already spend on AI governance.

**Signal B: the company publishes an NYC Local Law 144 bias-audit summary.** That means it uses an automated employment decision tool and has a compliance owner for it. Our course covers LL144, Colorado and the EU AI Act.

**Fit warning.** Our beachhead in `11_` is mid-market (100–1,999 employees). Several companies below are larger. Headcounts are **UNVERIFIED**: check on the company's site or LinkedIn company page before outreach and drop any that are far outside the range, or keep them only for the partnership route.

## 2. Accounts (checked 2026-12-04)
**Signal:** every press release and both audit PDFs were opened and confirmed on 2026-12-04, except Coveo, Pega and HeyMarvin, whose pages block automated reading (confirmed in search results only). **Headcount:** third-party estimates (Revelio Labs, Built In, PitchBook, LinkedIn bands); none is an official company figure. **Contact route:** taken from links on the company's own homepage. "Find by hand" means the site blocks automated reading. Open it in a browser. No personal emails were looked up or guessed.

### First batch (fits our 100–1,999 target)
| # | Company | Signal (confirmed) | Headcount (est.) | Contact route (company's own site) | Angle |
|---|---|---|---|---|---|
| 1 | **Seeq** (industrial AI, remote-first) | 42001 certified, effective 9 Nov 2026; CB A-LIGN (ANAB-accredited). Scope includes **governance of AI tools used by Seeq employees** | ~250–330 | info@seeq.com (on Seeq's AWS Marketplace listing; confirm on seeq.com) | Staff-awareness evidence; their scope explicitly covers employees' AI use |
| 2 | **Coveo** (AI search, Montréal; sells into EU) | 42001 certified, CB Schellman, 10 Nov 2026 (search result; page blocked) | ~750–800 | coveo.com/en/contact · info@coveo.com (published on homepage) | Awareness + EU AI Act Art. 4 literacy |
| 3 | **Bandwidth** (cloud comms, NYSE: BAND) | 42001 certified, products and operations worldwide, 20 Aug 2026 | ~1,100 | bandwidth.com/contact · /talk-to-an-expert | Awareness and internal-audit skills |
| 4 | **Greenhouse** (hiring software) | 42001 certified, 25 Feb 2026. Hiring AI: NYC LL144 / Colorado relevant | ~650–860 | greenhouse.com/contact · partner resource centre (/greenhouse-partner-resource-center) | **Two angles:** seats for own staff; referral partnership for their customers |
| 5 | **SOCi** (marketing platform, San Diego, remote) | 42001 certified, 23 Jan 2025. First recertification due by early 2028 | ~500–560 | Find by hand (soci.ai) | Awareness evidence before recertification |
| 6 | **Eleos Health** (behavioural-health AI) | 42001 certified, 12 Nov 2025; CB Mastermind | ~200–250 | eleos.health/contact-us | Healthcare: HIPAA plus AI governance |
| 8 | **HeyMarvin** (research software, Oakland) | 42001 certified, Oct 2025 (search result; page blocked) | ~51–200 | heymarvin.com/contact | Small: 5–10 seats; founder-level contact |

### Partnership route (they reach many employers)
| # | Company | Signal (confirmed) | Headcount (est.) | Contact route | Angle |
|---|---|---|---|---|---|
| 9 | **Harver** (assessments; owns pymetrics) | pymetrics LL144 bias-audit summary by BABL AI (annual, independent) | ~180–350 | Find by hand (harver.com) | Referral: their 1,300+ customers use hiring AI |
| 10 | **Gem** (recruiting software) | LL144 audit of "AI Ranking" by BABL AI, 12 Nov 2024 | 51–200 (LinkedIn band) | gem.com/contact · trust.gem.com | Referral, as #9 |
| 11 | **Cornerstone OnDemand** (learning platform) | 42001 certified, 6 Jan 2025 | Large | cornerstoneondemand.com/partners/ | Content partnership (list our course in their marketplace; research their content-partner terms first) |

### Enterprise (2,000+): later (owner 2026-12-04: mid-market first, scale to large companies after first revenue)
| Company | Note |
|---|---|
| Orion Innovation | Company says 6,200+ associates; 42001 certified (Oct 2026). Seats for consultants, or reseller |
| TeamViewer | 42001 certified (Nov 2026). German HQ: EU outreach needs a legitimate-interest note (`11_` §5); headcount not checked |
| Pega | 42001 certified (Feb 2026). Headcount not checked |
| Seismic | 42001 certified (Jul 2025). **Moved here 2026-12-04:** merger with Highspot closed 18 Aug 2026; Highspot alone ~1,024 staff, so the combined company is likely >2,000 (UNVERIFIED). Contact: seismic.com/contact |

### Scores (`python3 tools/lead_scoring.py score data/prospects.json`, 2026-12-04)
| Tier | Score | Account | Route |
|---|---|---|---|
| **HOT** | 64 | Greenhouse | seats + partnership |
| WARM | 57 | Harver (pymetrics) | partnership |
| WARM | 49 | Gem | partnership |
| WARM | 40 | Coveo, Bandwidth, SOCi | seats |
| WARM | 38 | Seeq, Eleos Health | seats |
| WARM | 38 | Cornerstone OnDemand | partnership (later) |
| WARM | 34 | Seismic (enterprise, later) | seats |
| WARM | 30 | HeyMarvin | seats |

Weights are the documented assumptions in `lead_scoring.py` (recalibrate after real wins and losses). Only Greenhouse reaches HOT, because it has two need signals (42001 + hiring AI). **Suggested first batch for your approval:** Greenhouse, Harver, Gem (Draft B), then Coveo, Bandwidth, Seeq, Eleos (Draft A). Attach `sales/SALES_SHEET.html` (as PDF) only when a prospect asks for details, and offer a review seat (`sales/README.md`).

**Still to do per account before sending:** log in the CRM sheet; for "find by hand", open the site and note the contact URL; Seismic re-checked 2026-12-04 (moved to enterprise/later).

**Sent 2026-12-11 (owner approved):** Coveo and Seeq by email (Draft A2). Bandwidth, Eleos, Greenhouse, Harver, Gem: web-form text handed to the owner. Follow-up once on Dec 18 if no reply.

## 3. Email drafts (not sent; owner approves each one)

### Short format (owner approved 2026-12-11; use these from Dec 12)
About 50 words, one question, one clickable link. Send as HTML (`See the course` linked to the course page that has the Buy button: **S2, S3 and F1 → https://learn.equalityconsultation.com/ai-literacy; S1 → https://learn.equalityconsultation.com/ai-governance**; owner approved 2026-12-17, replacing the main-site /training link, which has no Buy button) with a plain-text copy that spells out the full https:// address.
Signature: `The training team · Equality Consultation · {owner phone}` then small print `{postal address} · Reply "no thanks" to stop emails` (phone and address are not stored in this repo).

**S1: companies with an ISO/IEC 42001 certificate.** Subject: *Your next 42001 audit*
> Hi {Company} team, Congrats on your ISO/IEC 42001 certificate. When the auditor asks how your staff show AI awareness, what will you show them? Our short online course gives each person a Certificate of Completion and gives you a report ready to file. [See the course] Want a free seat to look around?

**S2: HR teams.** Subject: *AI in your hiring tools*
> Hi {Company} team, {state line} Does your recruiting team know what to look for? Our 2½-hour course shows them. [See the course] Want a free seat to try it?
- CA: "California now treats AI hiring tools like any other hiring decision, and the records have to be kept for four years."
- IL: "Illinois now bars AI in hiring that has a discriminatory effect, and candidates must be told when AI is used."
- CO: "From January 2027, Colorado gives candidates notice, an explanation and a human review when automated tools help decide."
- NY (approved 2026-12-16): "New York City already requires a bias audit and notice to candidates before AI tools are used in hiring."
- US, staffing elsewhere (approved 2026-12-16): "New AI hiring rules are arriving in California, Illinois, Colorado and NYC, and federal anti-discrimination law already covers AI hiring tools."

**S3: AI hiring-tool vendors.** Subject: *Your customers and AI hiring rules*
> Hi {Company} team, Your customers are dealing with new AI hiring rules in NYC, California and Colorado. We run a short course that gets their HR teams up to speed. [See the course] Open to a quick chat about pointing them our way?

**F1: one follow-up, 7 days after the first email (owner approved 2026-12-16; scheduled).** Sent as a reply in the same thread, only to people who did not reply, bounce or auto-reply "retired". Subject stays the same (Re:).
> Hi {Company} team, Quick nudge on my note last week. If AI shows up anywhere in your hiring, a 2½-hour course for your recruiters is the easiest fix. [See the course] Happy to send a free seat. Just reply "yes".
Same short signature and opt-out. No second follow-up.

### AI at Work in the same email (owner APPROVED 2026-12-20; daily sends use these from Dec 21)
Owner, 2026-12-20: sell both AI courses through the same email. One main offer stays first; AI at Work gets one line with its own link (**https://learn.equalityconsultation.com/ai-at-work**). S1, S3 and F1 stay as they are.

**S2 + AI at Work (replaces S2 from Dec 21).** Subject: *AI in your hiring tools*
> Hi {Company} team, {state line} Does your recruiting team know what to look for? Our 2½-hour course shows them. [See the course] For everyone else on your team, [AI at Work] covers safe, everyday AI use in 2 hours. Want a free seat to try either one?

(About 60 words. "See the course" → /ai-literacy; "AI at Work" → /ai-at-work. Plain-text copy spells out both full addresses.)

**S4: companies with no HR angle (new; AI at Work as the main offer).** Subject: *Your team and AI*
> Hi {Company} team, Your people probably already use AI for email, documents and meetings. Do they know what it gets wrong, and what not to paste in? Our 2-hour online course covers both, with a Certificate of Completion for each person. [See the course] Want a free seat to try it?

("See the course" → /ai-at-work. Same short signature and opt-out.)

### AI at Work price line (APPROVED 2027-01-02: Option A + the S4-B sentence; owner: "make the best marketing decision"; in the daily sends from Jan 4)
Replaces only the AI at Work sentence in S2-B. Prices must match checkout ($49 for 1–9, $39 for 10–49, $29 for 50–499).
- Current (approved): "Everyone else on your team? AI at Work gets them using AI safely in 2 hours."
- **Option A (recommended):** "Everyone else on your team? AI at Work gets them using AI safely in 2 hours, for $49 a person (less for bigger teams)."
- **Option B:** "Everyone else on your team? AI at Work gets them using AI safely in 2 hours: $49 a person, or $29 each for 50 or more."
- Optional matching S4-B sentence, added after "...with a Certificate of Completion for each person.": "It's $49 a person, less for bigger teams."

### Bold, friendly voice (owner APPROVED 2026-12-20; daily sends use S2-B, S4-B and F1-B from Dec 21; they replace S2 + AI at Work line, S4 and F1)
Owner, 2026-12-20: add AI at Work to the follow-up too, and make the emails friendly with the confident, direct energy of a top salesperson. Guardrails kept: short, one clear ask, no false urgency or scarcity, no "certified/accredited", Certificate of Completion only, same signature and "no thanks" opt-out. No celebrity names in the emails.

**S2-B: HR teams (would replace S2 + AI at Work line).** Subject: *AI in your hiring tools*
> Hi {Company} team, {state line} Your recruiters need to know what to look for, and this is the fastest way to get there: a 2½-hour online course they can finish this week. [See the course] Everyone else on your team? [AI at Work] gets them using AI safely in 2 hours. Reply "yes" and we'll set you up with a free seat.

**S4-B: companies with no HR angle (would replace S4).** Subject: *Your team and AI*
> Hi {Company} team, Your people are already using AI for email, documents and meetings. The real question: are they using it right? Our 2-hour online course shows them what AI gets wrong and what never to paste in, with a Certificate of Completion for each person. [See the course] Reply "yes" and the free seat is yours.

**F1-B: the one follow-up, now with both courses (would replace F1).** Reply in the same thread, 7 days later, only if no reply.
> Hi {Company} team, Following up, because this one matters: AI is already in your hiring tools and in your team's inbox. Two quick wins: a 2½-hour course for your recruiters ([AI Literacy for Teams]) and a 2-hour course for everyone else ([AI at Work]). Reply "yes" and we'll send you a free seat.

(Links: AI Literacy for Teams → /ai-literacy; AI at Work → /ai-at-work. Plain-text copy spells out both full addresses.)

The longer drafts below are kept for reference only.


### House voice (owner, 2026-12-06)
Friendly, upbeat and straight to the point; present the offer as something new; lead with the **equality** angle: Equality Consultation helps level the playing field.
- **Structure (every email):** 1) a short, warm hook about something genuinely new (a rule that just started, a new course); 2) one line on why it matters to *them*; 3) what we offer in two sentences, with the price; 4) the equality line; 5) one easy ask (a free review seat); 6) the opt-out and postal address (CAN-SPAM).
- **Under 120 words.** One exclamation mark at most. No fake urgency or invented deadlines; "new" must be true (new rules, new course).
- **Two equality angles, both true:** fairer hiring for candidates (the course teaches teams to catch biased AI tools), and a level field for mid-size employers, who get the same compliance training big companies build in-house, at a team price.
- **Links and addresses (owner, 2026-12-06):** send from and reply to **training@equalityconsultation.com**; course link (from 2026-12-17) https://learn.equalityconsultation.com/ai-literacy (Level 1) or /ai-governance (Level 2), the pages with price and Buy button; enquiry link https://equalityconsultation.com/contact?type=training&topic={course slug}; free review seat via the same enquiry link. (The earlier rule against linking platform pages directly is replaced by the owner's 2026-12-17 decision.)
- **Words we never use about our own courses:** certified, accredited, certification, credential(ing), approved by. We say "Certificate of Completion".

Claims check: Certificate of Completion only; no "certified", "accredited" or partner wording about our course; no PECB mention until an agreement is signed.

### Draft D: HR teams, Level 1 (new house voice)
**Subject:** New for HR teams: 2½ hours to fairer AI hiring

Hi {first name},

Something new for your HR team! AI hiring rules just landed in Illinois (2026) and California (2025), Colorado's arrive in 2027, and many AI screening features switch on quietly inside the tools you already use.

*AI Literacy for Teams* is a 2½-hour online course that shows recruiters and HR partners how to spot an unfair AI tool, use AI safely with candidate data, and raise a flag the right way. Each person gets a Certificate of Completion; you get a record for your files. $129 a person, $99 each for 5 or more.

At Equality Consultation our aim is simple: level the playing field, so every candidate gets a fair look and every team, not just the giants, has the know-how.

Want a free seat to try it first?

{Name}
Equality Consultation · {postal address}
Not for you? Reply "no thanks" and I won't write again.

### Where Level 1 outreach goes (owner, 2026-12-06: mostly Illinois, California, Colorado)
| Market | Why now (true, sourced) | Angle for the email | Status |
|---|---|---|---|
| **California** | Regulations in force since 1 Oct 2025: automated-decision systems are covered by FEHA; 4-year record keeping (S69) | "Already in force": records and fair-outcome checks | Owner focus |
| **Illinois** | Human Rights Act amendment in force since 1 Jan 2026: no AI with discriminatory effect, no ZIP-code proxies, notice duty (S68). Notice rules only **proposed** (May 2026) | "In force this year": notice and fair outcomes | Owner focus |
| **Colorado** | Automated-decision law applies from 1 Jan 2027; enforcement currently stayed by a court (S71, X.AI v. Weiser). AG-only enforcement | "Get ready before 2027": notice, explanation, human review. Never say "required now" | Owner focus |
| **New York City** | Local Law 144 in force since July 2023: bias audit, published results, 10 business days' notice | Teams already living with the law; employers' audit summaries are public, which makes prospects easy to find | **Yes: fourth Level 1 market (owner, 2026-12-11)** |
| Everywhere else (US) | Federal anti-discrimination law applies to AI tools in every state (Title VII, ADA, ADEA) | Fair hiring; no state hook | Later |

Level 2 (Running AI Governance) is **not** state-based: its buyers are companies with ISO/IEC 42001 certificates or EU exposure, anywhere in the US (Drafts A2, C).

**Owner, 2026-12-06: broaden.** No company-size limit for either level, and no cap per state; the earlier "10–15 per state" was only the first hand-researched batch. Level 1: any employer that hires (AI features sit inside common hiring tools). Level 2: any company with an ISO/IEC 42001 certificate or EU exposure, small to 2,000+.
Coverage notes (from memory; **UNVERIFIED** until checked against the statutes and added to `21_SOURCE_REGISTER.md`): federal Title VII and the ADA cover employers with 15+ employees, the ADEA 20+; California FEHA 5+; the Illinois Human Rights Act 1+; NYC Local Law 144 has no size threshold; **Colorado: no employee-count exemption in the enacted text, applies to decisions on or after 1 Jan 2027 (VERIFIED, S74)**. Very small employers can still buy single Level 1 seats ($129).
How we scale (limits are practical, not targeting): a new sending domain must warm up (start at about 20–50 emails a day, rising over 4–6 weeks) or mail lands in spam; each list comes from public sources (NYC bias-audit pages, certification bodies' public 42001 directories, hiring-tool vendors' customer pages, job posts naming AI hiring tools); plus channels that reach many companies at once: hiring-tool vendors, PEOs and HR outsourcers, employment-law firms, HR consultancies, SHRM state and local chapters (sponsorships/talks), and the main site (`/training`).
**Volume lists built 2026-12-06:** `data/leads/` (2,064 IL/CA/CO employers for Level 1; 333 ISO/IEC 42001 companies for Level 2; 71 hiring-AI vendors and employers from NYC bias audits). See `data/leads/README.md`.
Earlier guidance kept for the first batch: **Who to contact in these states:** mid-size employers (100–1,999 staff) with their own recruiting team, high hiring volume, and an applicant tracking system with AI features (vendor customer pages and job posts that name the tool). Titles: Head of Talent Acquisition, HR Director, HR Operations / HRIS lead. Contact routes from published business addresses only; no cold texts or calls (TCPA).

### Draft D-CA: California HR teams
**Subject:** New for California HR teams: AI hiring tools and your 4-year records

Hi {first name},

Quick one for your HR team! Since October 2025, California's civil-rights rules cover AI tools used in hiring, and the related records have to be kept for four years.

*AI Literacy for Teams* is a new 2½-hour online course that shows recruiters and HR partners how to spot an unfair AI tool, use AI safely with candidate data, and raise a flag the right way. Each person gets a Certificate of Completion; you get a training record for your files. $129 a person, $99 each for 5 or more.

At Equality Consultation we're here to level the playing field: a fair look for every candidate, and the same know-how for your team as the giants have.

Want a free seat to try it first?

{Name} · Equality Consultation · {postal address}
Not for you? Reply "no thanks" and I won't write again.

### Draft D-IL: Illinois HR teams
**Subject:** Illinois' AI hiring rule is live: a 2½-hour course for your HR team

Hi {first name},

Something new for your HR team! Since January, Illinois law says AI used in hiring, promotion or discipline must not have a discriminatory effect, ZIP codes can't stand in for protected traits, and people must be told when AI is used.

*AI Literacy for Teams* is a new 2½-hour online course that helps recruiters and HR partners spot an unfair AI tool, handle candidate data safely, and answer "was AI used?" with confidence. Certificate of Completion for each person, a training record for you. $129 a person, $99 each for 5 or more.

Equality Consultation exists to level the playing field, for candidates and for teams like yours.

Shall I send a free seat so you can try it?

{Name} · Equality Consultation · {postal address}
Not for you? Reply "no thanks" and I won't write again.

### Draft D-CO: Colorado HR teams
**Subject:** Colorado's AI decision rules arrive in 2027: get your HR team ready

Hi {first name},

A heads-up for your HR team! From January 2027, Colorado's new law gives people notice, an explanation and a human review when automated tools are used in decisions like hiring.

*AI Literacy for Teams* is a new 2½-hour online course that gets recruiters and HR partners ready: spotting unfair AI tools, using AI safely with candidate data, and handling requests for explanation or review. Certificate of Completion for each person. $129 a person, $99 each for 5 or more.

At Equality Consultation our aim is a level playing field: fair decisions for people, and a fair start for your team.

Want a free seat to look around?

{Name} · Equality Consultation · {postal address}
Not for you? Reply "no thanks" and I won't write again.

Before sending D-CO: recheck the X.AI v. Weiser stay (scheduled Dec 17) and the start date.

### Draft A2: 42001 companies, Level 2 (house voice; replaces Draft A once approved)
**Subject:** Fresh 42001 certificate? Here's the easy bit for your audit

Hi {first name},

Congratulations on {Company}'s ISO/IEC 42001 certificate! Next up is the surveillance audit, where auditors ask how your people show AI competence and awareness (clauses 7.2 and 7.3).

*Running AI Governance* is a new, self-paced 8-hour course on the EU AI Act, US state rules, ISO/IEC 42001 and NIST AI RMF. Every learner gets a verifiable Certificate of Completion, and you get a completion report ready to file. Team seats from $395 to $495.

We built it so mid-size teams get the same depth big companies build in-house: a level field.

Shall I send you a free seat to look around?

{Name}
Equality Consultation · {postal address}
Reply "no thanks" or use {opt-out link} to stop emails.

### Draft A: companies with a new 42001 certificate (first batch, #1–8)
**Subject:** AI awareness evidence for your 42001 surveillance audit

Hi {first name or "there"},

Congratulations on {Company}'s ISO/IEC 42001 certificate ({month year}).

At the first surveillance audit, auditors usually ask how you show that people working on or with AI are competent and aware (clauses 7.2 and 7.3). We run a self-paced online course, *Running AI Governance*, that takes about 8 hours. It covers the EU AI Act, US state rules (NYC, Colorado, Texas), ISO/IEC 42001 and NIST AI RMF. Each learner gets a Certificate of Completion with a public verification link, and you get a printable completion report you can file as a record of the training. Team seats start at USD 495. If your privacy, risk or audit staff hold IAPP or ISACA credentials, they can self-report the hours toward the continuing education they already have to earn.

Would a free seat for you to review the course be useful? If it's not relevant, just say so and I won't follow up.

{Name}
Equality Consultation · {postal address}
Reply "no thanks" or use this link to stop emails: {opt-out link}

### Draft C: risk, audit and security leads (ISACA angle; same accounts, second contact)
**Subject:** AI governance training that counts toward CISA/CRISC hours

Hi {first name},

Your internal audit and risk team will be asked to review how {company} governs AI: under ISO/IEC 42001 clause 9.2, under the EU AI Act, or because the board asks. *Running AI Governance* is a self-paced, about 8-hour online course on exactly that: the EU AI Act, US state rules, ISO/IEC 42001 and NIST AI RMF, with graded assessments.

Each learner gets a Certificate of Completion that shows the hours and can be verified online. ISACA accepts self-study courses toward CISA, CISM, CRISC and CGEIT continuing education when the certificate shows the hours and the subject fits the credential, so the time can count twice. ISACA decides what it accepts, and we are not affiliated with ISACA.

Team seats start at USD 495 (minimum 5). Would a 15-minute look at the course be useful?

{name} · Equality Consultation · {postal address}
To opt out of further emails, reply "no thanks".

### Draft B: hiring-AI vendors, partnership (#4, #9, #10)
**Subject:** Training for your customers on AI-in-hiring rules

Hi {first name or "there"},

I saw {Company}'s published bias-audit summary under NYC Local Law 144 (for Greenhouse: your ISO/IEC 42001 certificate). Your customers face the same rules, plus Colorado's new automated-decision law (from 2027) and the EU AI Act for high-risk hiring tools.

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
- Harver/pymetrics LL144 summary: https://www.sc.com/en/uploads/sites/66/content/docs/Harver_SSP_Public-Summary-2.pdf
- Gem LL144 audit: https://talent.okta.com/rs/987-NDK-658/images/gem-independent-bias-audit.pdf
- LL144 rule that the summary must be published: https://www.nyc.gov/assets/dca/downloads/pdf/about/DCWP-AEDT-FAQ.pdf
- Headcount estimates (2026-12-04): reveliolabs.com, builtin.com, pitchbook.com, LinkedIn company pages, himalayas.app (HeyMarvin), simplify.jobs (SOCi), orioninc.com (Orion's own figure)
