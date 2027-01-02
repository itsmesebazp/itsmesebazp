# 19 — Launch Checklist, Risk Register & Go/No-Go

**Version:** 1.0 · **Decision date:** 2026-12-02

## 0. Revised decision (v1.1, 2026-12-03)
With the owner's lean, fully online, auto-graded model, the cash barrier is gone (about USD 120 start, about USD 20/month). The decision changes from "validation sprint first" to **GO: build and soft-launch**, with these conditions:
1. Customer demand is still unproven. The revenue figures in `16_` are assumptions. Owner time spent on outreach replaces ad spend.
2. Launch P1 + P2 first. P3 is renamed "AIGP Practice Tests". IAPP states that only its Official Training Partners may deliver IAPP certification *training*, so we sell practice and study tools, not "AIGP training".
3. Outbound emails go from the project email account once it is connected, with owner approval per campaign (CAN-SPAM).
4. Next build step: real sign-in for company seats (company admin adds learners; each learner gets their own record and certificate; employer report export).

Human tasks that remain, as owner duties not costs: approve outreach campaigns; reply to sales conversations; sign any agreement (PECB, IAPP); fix errors that learners report.

## 1. Go / no-go scoring (handoff §19)
| Criterion | DPCert model | Pivoted model | Rationale (pivoted) |
|---|---|---|---|
| Market demand | 5 | 7 | Regulatory triggers [S11, S19, S20] + hiring growth [S37–S40]; willingness to pay unvalidated |
| Competition attractiveness | ? | 5 | Crowded for individual AIGP prep [S36] and free literacy [S43]; gap in mid-market team programmes is a hypothesis |
| Authorization accessibility | 1 | 8 | P1–P3 need no approval; PECB pathway clear [S33] |
| Startup affordability | ? | 7 | About USD 53k startup + about USD 82k peak cash (realistic) |
| Online delivery potential | ? | 9 | Fully online |
| Instructor availability | ? | 6 | AIGP/CIPP holders exist; good SMEs are expensive |
| Curriculum defensibility | ? | 5 | Original artefacts and crosswalk help; content is copyable over time |
| Automation potential | ? | 8 | Most journey steps automatable; see A below |
| Corporate sales potential | ? | 6 | Clear buyer; long-ish B2B cycles |
| Recurring revenue potential | ? | 4 | Only P2 seats + subscription recur; renewal unproven |
| **Average** | n/a | **6.5** | |

### Mandatory gates
| Gate | DPCert model | Pivoted model |
|---|---|---|
| Real customer? | Unknown | **Provisional pass**: need is evidenced; paid demand to be proven in sprint |
| Verified authorization pathway? | **FAIL** [S02] | Pass |
| Legally able to provide service? | Unknown | Pass (with claims discipline) |
| Qualified instructors hireable? | Unknown | Pass (to confirm with quotes) |
| Profitable price? | Unknown | Provisional pass (model only) |
| CAC within realistic budget? | Unknown | **Unproven**: sprint decides |

### Decision
* **DPCert-authorised training provider: HOLD.** Not verifiable. Becomes REJECT if DPCert can't be verified within 30 days of outreach (RB-01).
* **Pivoted "Governed AI Academy": CONDITIONAL GO for a 90-day validation sprint only** (budget about USD 15k: SME 40 h, landing pages, USD 2–4k ads, legal claims review). Full launch spend only if §16.6 thresholds are met.

## 2. Validation sprint (V-steps)
| ID | Step | Pass threshold |
|---|---|---|
| V-1 | 25 discovery calls with Heads of Privacy/Compliance in the beachhead | ≥ 40% confirm an unmet need *and* budget in the next 2 quarters |
| V-2 | Pre-sell team pilots (deposit or signed PO) | ≥ 10 paid / deposit commitments |
| V-3 | Keyword research for §12 clusters | Commercial clusters ≥ 1k monthly US searches combined (**assumption**) |
| V-4 | Landing-page smoke test, USD 2k ads | Email capture ≥ 3%; CPL ≤ USD 40 |
| R-1 | Re-verify all VERIFIED-SECONDARY / BACKGROUND sources against primary texts (unrestricted network) | 100% of sources used in P1 M1–M3 |

## 3. Launch checklist
**Business & legal:** ☐ entity formed ☐ brand name cleared (L-03) ☐ domain ☐ insurance bound ☐ terms, privacy, refund, accessibility statements (counsel) ☐ claims register signed off ☐ EU VAT / sales-tax set up
**People:** ☐ Lead SME contracted ☐ legal reviewer ☐ clinic facilitator ☐ founder AIGP passed ☐ (P4) PECB trainer certified
**Content:** ☐ R-1 complete ☐ P1 M1–M8 written + SME-approved ☐ ≥ 180 P1 items approved, 0 LOs uncovered ☐ pass mark set (QA-05) ☐ P2 tracks ☐ accessibility audit
**Platform:** ☐ LMS tenant ☐ Stripe + invoicing ☐ CRM + schema ☐ certificate service with production key + verify page ☐ AI tutor grounded on approved claims only ☐ backups
**Test (Level 3):** ☐ 5 test learners end-to-end ☐ refund flow ☐ failed-gate certificate block ☐ tampered-certificate verification fails ☐ unsubscribe ≤ 10 business days ☐ employer evidence-pack export
**Go-to-market:** ☐ 4 pillar articles ☐ diagnostic live ☐ first campaign approved (RB-02) ☐ 2 referral partners
**External approvals (not required for P1–P3):** ☐ PECB partner agreement (P4) ☐ DPCert verification (P5)

## 4. Risk register
| ID | Risk | L | I | Mitigation |
|---|---|---|---|---|
| RK-01 | DPCert is not a legitimate or recognised body | High | Med | Pivot done; fail-closed criteria (`04_`) |
| RK-02 | Low willingness to pay vs free literacy courses | Med | High | Sell evidence pack + practitioner depth, not generic literacy; sprint |
| RK-03 | Content goes stale after rapid legal change | High | High | J-08 + SME retainer + change control |
| RK-04 | Training mistaken for legal advice → liability | Med | High | Disclaimers, tutor rules, E&O insurance |
| RK-05 | Claims overstatement (certification/compliance) | Med | High | Claims register, QA-09, certificate wording hard-coded |
| RK-06 | AI tutor hallucination | Med | Med | Grounded retrieval, labels, weekly sampling |
| RK-07 | CAC too high for mid-market | Med | High | Partnerships, inbound diagnostic, sprint thresholds |
| RK-08 | IAPP trademark objection | Low | Med | Nominative use + disclaimer; counsel review |
| RK-09 | Regulatory softening reduces urgency (e.g. Omnibus) | Med | Med | Position on operational governance + customer due-diligence demand, not only fines |
| RK-10 | Key-person dependency on one SME | Med | Med | Two reviewers; documented style guide |
| RK-11 | Research basis is partly secondary (network-restricted session) | High | Med | R-1 before publication |

## 5. Handoff summary (handoff §20 A–F)

**A. Automatable now:** market discovery and evidence capture (J-01..J-04), lead scoring, outreach *drafting*, proposal and quote generation, enrollment and seat provisioning, reminders, practice tests and study plans, certificate generation and verification, support tier-1, regulatory and competitor watch with change tickets, financial-model reruns, reporting.

**B. Needs a qualified human:** approval of all technical and legal content and every exam item; pass-mark setting; artefact grading sign-off and appeals; live clinics; legal review of claims, terms and privacy; discovery calls and non-standard deals; campaign approval; DPCert and PECB relationship decisions.

**C. Needs external approval:** PECB Partner Agreement + PECB Certified Trainer (P4); DPCert partner status (P5, unverified); IAPP OTP (optional, later); future ANAB E2659 / IACET (separate opportunities). P1–P3 need none.

**D. Needs money:** validation sprint about USD 15k; full startup about USD 53k; peak cash about USD 82k realistic (USD 129k conservative); founder AIGP USD 649–799; PECB 42001 LI about USD 2k; standards about USD 400–900; legal about USD 6k; insurance (quotes needed).

**E. Still unknown:** whether DPCert exists as a legitimate body and its terms; PECB revenue share, courseware cost and online/contractor rules; whether IAPP's OTP covers AIGP; AIGP Body of Knowledge current version; IAPP CPE eligibility of our course; Omnibus high-risk application dates; Texas TRAIGA status; ISO/IEC 42005/42006 status; keyword volumes; competitor prices and complaints; real willingness to pay, CAC and renewal rates; SME market rates; insurance premiums; LMS final pricing.

**F. Should it proceed?** **Not as a DPCert business (HOLD).** **Yes, conditionally, as an independent responsible-AI training business**: run the 90-day, about USD 15k validation sprint. Commit the full launch budget only if V-1 to V-4 pass. If paid demand matches the conservative scenario, stop. In that case the best reuse of this work is as content for Opportunity #6 (ISO AI Governance) / #18 (IAPP Privacy & AI Governance), which overlap heavily with this one. Consider merging #1, #6 and #18 into a single AI-governance business before building those separately.

**Status update (2026-12-04).** Of list A, these now run on the platform or as tools: proposal and quote generation (with an owner-approval stamp for non-list pricing), enrolment and seat provisioning, learner reminders and the monthly admin digest, practice tests, timed simulations and personal study plans, a free diagnostic, certificate generation and verification, tier-1 support (help centre; AI tutor off until an API key exists), the acquisition dashboard and financial-model reruns. Still manual: market discovery (J-01..J-04), regulatory and competitor watch. Full map: `HANDOFF_DELIVERABLES.md`.
