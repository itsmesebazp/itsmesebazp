# 16 — Financial Model

**Version:** 1.0 · **Model:** `tools/financial_model.py` → `data/financial_scenarios.csv` (24 months × 3 scenarios)
**Warning:** every volume, price and software cost is an **assumption**. No demand figure here is evidence. Founder salary is **excluded**.

## 1. Startup costs (USD, assumptions)
| Item | Amount |
|---|---|
| Company formation + registered agent | 800 |
| Legal review (terms, privacy, claims register) | 6,000 |
| Trademark search + 1-class filing | 1,500 |
| Insurance first-year deposit (E&O / professional + cyber) | 1,800 |
| SME content review (120 h × 150) | 18,000 |
| Instructional design + video | 9,000 |
| Standards purchases (ISO/IEC 42001, 23894, etc.) | 900 |
| Website, brand, landing pages | 3,500 |
| Founder AIGP exam, non-member [S30] | 799 |
| PECB 42001 LI course + exam for trainer path [S34] | 2,000 |
| Validation sprint ads + tools | 4,000 |
| Contingency 10% | 4,800 |
| **Total** | **53,099** |

DPCert partner fees: **unknown** (excluded).

## 2. Monthly fixed costs (USD 5,630, assumptions)
LMS 400 · CRM/email 250 · hosting/analytics 80 · automation 100 · AI tutor base 150 · bookkeeping 300 · insurance 150 · SME regulatory retainer (8 h) 1,200 · part-time ops/sales-approval contractor 3,000.

## 3. Variable costs
Payment fees 3.2% · refunds 4% · AI tutor USD 2.50 per active learner · live clinic USD 25 per P1 learner · sales commission 10% on corporate revenue · P4: 40% partner share (**UNVERIFIED**) + USD 150 trainer delivery per learner.

## 4. Scenario outputs (from `python3 tools/financial_model.py`, rerun 2026-12-04 with the owner-confirmed seat tiers: blended corporate seat USD 465, was 550)
| Metric | Conservative | Realistic | Aggressive |
|---|---|---|---|
| Steady-state monthly volume | 3 P1 indiv · 4 P1 corp · 60 literacy seats · 5 P3 · 1 P4 | 7 · 12 · 200 · 12 · 3 | 15 · 30 · 600 · 25 · 8 |
| Marketing / month | 3,000 | 4,500 | 8,000 |
| Revenue Y1 | 39,794 | 139,016 | 404,136 |
| Revenue Y2 | 110,815 | 338,507 | 915,437 |
| Monthly revenue at M24 | 10,364 | 31,544 | 84,422 |
| Gross margin Y2 | 82.5% | 81.1% | 80.2% |
| Contribution after marketing Y2 | 50.0% | 65.1% | 69.7% |
| Profit Y1 | −68,876 | −1,431 | 183,146 |
| Profit Y2 | −12,119 | 152,929 | 570,510 |
| First profitable month | **not within 24** | 7 | 4 |
| Cumulative break-even month | **not within 24** | 17 | 9 |
| Peak cash requirement | 134,094 | 83,554 | 71,266 |
| Break-even volume (P1 corporate-seat equivalents / month) | 25 | 29 | 39 |
| Corporate account CAC | 6,750 | 3,862 | 2,900 |
| Corporate account LTV | 7,783 | 10,106 | 13,591 |
| LTV : CAC | 1.15 | 2.62 | 4.69 |
| CAC payback (months) | 15.5 | 8.9 | 6.7 |

A corporate account is modelled as 4 P1 seats + 150 literacy seats (note: the literacy course is **deferred** until after first revenue, owner 2026-12-04, so near-term revenue relies on P1 seats alone; and the confirmed minimum order is 5 seats); LTV uses a 72% contribution margin and P2 renewal rates of 55 / 70 / 80%.

## 5. Reading the model
* **Conservative fails** on LTV:CAC (1.15 < 3) and never reaches cumulative break-even within 24 months. If validation shows conservative-level demand, **stop or reposition**.
* **Realistic** depends on about 1.3 new corporate accounts per month by month 12 and 70% literacy renewal. Both are untested.
* The biggest sensitivities are P2 seat volume and renewal rate (the only recurring line), then CAC. Change the inputs and rerun.

## 6. Validation thresholds (go to full launch only if met)
≥ 10 paid pilots or deposits in 90 days · ≥ 3 corporate accounts with ≥ 50 literacy seats · blended CPL ≤ USD 40 · discovery-call → proposal ≥ 30%.
