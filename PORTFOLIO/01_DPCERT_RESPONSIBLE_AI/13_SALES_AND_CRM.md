# 13 — Sales & CRM

**Version:** 1.0 · Schema: `data/crm_schema.sql` · Scoring: `tools/lead_scoring.py`

## 1. Price list (ASSUMPTIONS, test in validation sprint)
| Product | Individual | Corporate |
|---|---|---|
| P1 Practitioner | USD 595 (owner-confirmed 2026-12-11) | **Owner-confirmed 2026-12-04:** 5–9 seats USD 495 · 10–24 USD 445 · 25–49 USD 395 · 50+ quote; minimum 5 seats. (Basis: `reports/AI governance training seat pricing.md`) |
| P2 Literacy | — | USD 36/seat/yr (min 50) · 500+ seats USD 28 · enterprise quote > 2,000 |
| P3 AIGP Readiness | USD 349 (exam fee paid to IAPP separately) | 5+ seats USD 299 |
| P4 42001 LI | after PECB agreement | — |
| AI Law Update subscription | USD 29/mo | Included for P1 corporate customers in year 1 |

**Discount policy:** AI may apply the published tier prices and one 10% pilot discount. Anything else (extra discounts, custom terms, MSAs, data-processing addenda edits, liability caps) sets `needs_human_approval = 1`.

## 2. Pipeline stages (mirrors handoff §10-D)
`01_discovered → 02_qualified → 03_contact_verified → 04_outreach_prepared → 05_outreach_sent (approved) → 06_responded → 07_needs_identified → 08_proposal_sent → 09_proposal_accepted → 10_paid → 11_enrolled → 12_completed → 13_followup_upsell`

| Stage | Automated | Human |
|---|---|---|
| 01–02 | Discovery jobs, scoring | Weekly spot-check of 10 records for data quality |
| 03 | Email verification (role/business addresses only) | — |
| 04–05 | Draft personalised to evidence | **Approve campaign + template** |
| 06–07 | Reply classification, meeting booking, needs questionnaire | Discovery call (founder) |
| 08 | Proposal generated from template + price list | Approve if non-standard |
| 09–10 | E-sign of standard order form, Stripe invoice / PO | Sign non-standard contracts |
| 11–12 | Seat provisioning, reminders, completion reports | — |
| 13 | Renewal and upsell sequences at day 300 | Account review for > USD 10k |

## 3. Generated documents (templates)
**Proposal (auto):** customer context (cites the evidence that triggered outreach) · recommended mix (e.g. 3 × P1 for governance team + P2 for all AI users) · outcomes (artefacts, evidence pack) · price table · timeline · credential disclosure · terms link.
**Quote / invoice:** Stripe. **PO support:** net-30 for verified companies.
**Follow-ups:** day 3, 7, 14 after proposal; stop on reply or opt-out.
**Renewal reminder:** day 300 and day 330 of the P2 term, with a completion report attached.

**As built (2026-12-04):** quotes/proposals: `PLATFORM/tools/quote.py` (prices from `program.json` tiers, enrolment steps, key terms; any discount, custom price or 50+ seats is stamped **OWNER APPROVAL NEEDED** until re-generated with `--owner-approved`). Sample: `sales/SAMPLE_QUOTE.html`. Invoices: Stripe (once connected). Pipeline state: `data/pipeline.json` (stage per account, outreach, replies, spend), read by the dashboard below.

## 4. Dashboard metrics (definitions)
Leads = new accounts discovered · Qualified = tier HOT/WARM · Reply rate = replies / delivered · Meetings · Proposals · Win rate = accepted / proposals · CPL = channel spend / leads · CAC = (sales + marketing spend) / new paying customers · Revenue per customer · Repeat rate = customers with a second purchase within 12 months · LTV = avg gross-margin revenue × expected lifetime (`16_`).
**As built:** `python3 PLATFORM/tools/acquisition_dashboard.py --business 01_DPCERT_RESPONSIBLE_AI --out 01_DPCERT_RESPONSIBLE_AI/reports/ACQUISITION_DASHBOARD.html [--db platform.db]` computes all of the above from `data/prospects.json`, `data/pipeline.json` and paid platform orders. Metrics with no data show "n/a"; LTV stays n/a until a renewal cycle of real data exists.
