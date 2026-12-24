# 11 — Customer Acquisition

**Version:** 1.0 · **Policy:** human approval for every outbound campaign until the compliance gates in §5 are passed.

## 1. Target-account definition (beachhead)
> **Owner, 2026-12-04:** the goal also includes **large companies buying many seats**. Targets are mid-market (below) **and** large enterprises (2,000+ employees) with the same evidence signals. Enterprise deals are slower (procurement, security review) but larger.
> **Update (owner, same day): mid-market first; large-company scale later**, after first revenue.

Mid-market (100–1,999 employees) companies with **evidence** of: AI in a consequential decision (hiring, lending, insurance, housing) **or** EU sales **or** an AI-governance or privacy-AI job posting **or** ISO/IEC 42001 pursuit. Scoring: `tools/lead_scoring.py` (HOT ≥ 60 *and* a need signal; WARM ≥ 30; else COLD).

## 2. Discovery sources (automated jobs, `14_` J-01…J-04)
| Source | What we extract | Rule |
|---|---|---|
| Public job boards and employer career pages | Postings mentioning "AI governance", "responsible AI", "AI Act", "AIGP", "ISO 42001" | Respect robots.txt and ToS; prefer official APIs or feeds; store URL + date |
| Company newsroom / press | AI product launches, EU expansion, funding | Business facts only |
| Certification-body announcements | Organisations announcing 42001 certification (e.g. BSI press [S41]) → upsell for internal auditors and literacy | Public announcements only |
| Public procurement portals (SAM.gov, TED, UK Find a Tender, state portals) | Tenders for AI governance, privacy or AI training | Year 2 bidding |
| Association directories (IAPP chapters, HR-tech associations) | Partnership targets | Partnerships, not scraping members |
| Inbound (diagnostic, downloads, webinars) | Consented leads | Highest priority |

Not permitted: purchased lists, scraping personal social profiles, guessing personal emails, impersonation.

## 3. Funnels
**Individuals (P1, P3):** SEO content + free AIGP diagnostic → 5-email education sequence → checkout. Offers: transparent price, 14-day refund before 30% progress.

**Corporate (P1 + P2):** account research → role-based outreach to Head of Privacy, GC or Compliance (approved templates) → 20-min training-needs call → auto-generated proposal (`13_`) → pilot (P1 × 2 seats + P2 × 50) → annual agreement.

**Institutional partnerships:** privacy-law firms and AI-governance consultancies (referral fee 10–15%, **assumption**); HR-tech platforms (embed P2 for customers); community colleges / workforce boards (Year 2); TrustArc-type assurance vendors (co-marketing; **no partnership exists**).

**Recurring:** P2 annual seats; "AI Law Update" quarterly briefing subscription (USD 29/mo, **assumption**); new-hire seats; P1 alumni refresher at 12 months.

## 4. Channel plan (validation sprint → launch)
| Channel | Sprint (90 d) | Launch budget/mo | KPI |
|---|---|---|---|
| SEO / content (10 pillar articles, crosswalk pages) | Write 4 | Included | Organic sessions, diagnostic starts |
| Free diagnostic | Build | — | Start→complete ≥ 60%; email capture ≥ 25% |
| LinkedIn founder content (organic) | 3 posts/week | — | Profile → site clicks |
| Search ads (high intent: "AIGP practice exam", "ISO 42001 training") | USD 2,000 test | USD 1,500 | CPL < USD 40 (**assumption**) |
| Outbound (human-approved) | 150 accounts, 3-step sequence | Daily cap 50 | Reply ≥ 5%, meeting ≥ 1.5% |
| Webinars ("Colorado 2027 readiness", "Art. 4 literacy evidence") | 1 | Monthly | Registrants → SQL ≥ 10% |
| Partners / referral | 5 conversations | — | 2 signed referral partners |

## 5. Outreach compliance gates (must pass before bounded automation)
1. Claims register check on every template (`17_` CR-*).
2. CAN-SPAM: accurate headers, non-deceptive subject, postal address, one-click opt-out honoured ≤ 10 business days [S50].
3. EU/UK contacts: legitimate-interest assessment on file; per-country ePrivacy check; role mailboxes preferred [S52].
4. No SMS or automated calls (TCPA) [S51].
5. Suppression list checked before every send; complaint rate < 0.1%; bounce < 2%.
6. After 4 weeks at thresholds with 0 compliance defects: allow auto-send of **approved** templates to HOT/WARM accounts within the daily cap. Any new template or segment needs human approval again.

## 6. Acquisition dashboard (metrics defined in `13_` §4)
Leads · qualified leads (by tier) · outreach volume · reply rate · meetings · proposals · win rate · cost per lead · CAC (blended and by channel) · revenue per customer · repeat purchase · LTV.
