# Pricing review (2027-01-01)

Owner asked: are our prices competitive? Short answer: **Running AI Governance yes, AI Literacy for Teams yes, AI at Work no** (it costs 3–5 times what comparable all-staff AI courses charge). Price changes are **the owner's decision**; the numbers below are a candidate only.

"VERIFIED" = price read on the vendor's own page on 2027-01-01. "UNVERIFIED" = search result only. € prices at about $1.05 per € (rough; check before quoting).

## 1. Our prices today (all match checkout, checked live 2027-01-01)
| Course | Length | 1–4 seats | Volume |
|---|---|---|---|
| AI Literacy for Teams (HR / hiring) | ~2.5 h | $129 | $99 (5–24), $79 (25–49) |
| AI at Work (every employee) | ~2 h | $129 | $99 (5–24), $79 (25–49) |
| Running AI Governance | ~8 h | $595 | $495 (5–9), $445 (10–24), $395 (25–49) |

## 2. What competitors charge
### All-staff AI literacy (compare with AI at Work)
| Vendor | Length | Certificate | Price per learner | Status |
|---|---|---|---|---|
| euai-act.com AI Literacy Course | ~100 min | Team completion record | €29 (1–9), €24 (10–49), €19 (50+) | VERIFIED |
| AI Academy (aiacademy.eu) AI Essentials | ~2 h | Verifiable certificate | €29 early-bird (list €39) | VERIFIED |
| secints.com EU AI Act training | ~45 min | Certificate per person | €49; company licence up to 25 people €690 | VERIFIED |
| Fast Lane AI literacy | 45 min | — | €49.90 (10–50) down to €19.90 (501–1,000) | UNVERIFIED |
| compliance-kit.eu | — | — | Company licence up to 25 users from €490 | UNVERIFIED |
| Ethena (whole compliance catalogue, includes a GenAI course) | — | Transcript | $50 per learner per year for the entire catalogue | VERIFIED |
| IT Governance AI staff awareness | — | — | £19 | UNVERIFIED |

### AI in hiring / HR (compare with AI Literacy for Teams)
| Vendor | Length | Price | Status |
|---|---|---|---|
| The Automated Series, "Keeping the Human in the Loop in AI Hiring" | ~60 min, certificate of completion | $49, no team pricing | VERIFIED |
| AIHR AI-for-HR certificates | ~35 h | about $975–$1,125 | UNVERIFIED |
| AIRS CASR | live + 20–30 h | $995 | UNVERIFIED |
| University AI-for-HR certificate (Ziplines) | 5 weeks | $1,850 | UNVERIFIED |

### AI governance practitioners (compare with Running AI Governance)
| Vendor | Length | Price | Status |
|---|---|---|---|
| IAPP AIGP Online Training | 13 h equivalent, certificate of attendance, exam extra ($799) | $1,195 non-member / $995 member | VERIFIED |
| PECB-partner ISO 42001 Lead Implementer eLearning with exam | — | about $560–$900 | UNVERIFIED (Dec 4 report) |
| Maven live cohorts | 6 weeks live | $1,297–$2,500 | VERIFIED Dec 4 |

## 3. Verdict
- **Running AI Governance: competitive.** $595 for one person is half of IAPP's $1,195 (which also lacks an exam), and the team prices ($395–$495) sit in the mid band from the Dec 4 study. Keep.
- **AI Literacy for Teams: competitive.** Per hour it matches the one direct rival (about $52/h against $49/h), and it covers US state and city hiring laws plus admin reports the $49 course lacks; full AI-for-HR certificates cost $975 and up. Keep.
- **AI at Work: overpriced.** Buyers of all-staff training buy for everyone, and rivals with certificates charge €19–€49 per person. A 100-person company pays us **$7,900**; at euai-act.com's 50+ price the same 100 people cost about **€1,900**. It is also capped at 49 seats online, though all-staff buyers often have more.

## 4. Candidate for AI at Work (owner to decide)
- **$49 list (1–9), $39 (10–49), $29 (50–499), quote 500+.** Raise the online cap from 49 to 499 seats. 100 people would then cost $2,900.
- Why this level: at or just above the EU rivals, so it doesn't look cheap, and still about $25–$50 an hour of content. Revenue per seat falls, but the order size most all-staff buyers need (50–500 people) becomes buyable on a card.
- What changes if approved: only `ai_at_work/course/program.json` `checkout` (prices read straight from it on the course page, buy page, home page and main-site sync); S4 emails don't state prices, R2/R3 replies do (update them to match); the main site needs a sync.
- Alternative: keep $129 but lead with team bundles (e.g. 25 people for $990, as secints does at €690). Simpler message, smaller change.

## 5. Website check (2027-01-01)
- learn.equalityconsultation.com: every course page and buy page shows exactly what checkout charges. **Fixed today:** the home page cards showed Running AI Governance as "$495 team price" but the short courses at their single-seat price; every card now shows the single-seat price and the lowest volume price, read straight from checkout.
- equalityconsultation.com/training: short courses match. **Running AI Governance still says "Enquire" for 1–4 people** instead of $595: needs the owner's main-site sync (`tools/sync.py`, then `deploy.bat`).
