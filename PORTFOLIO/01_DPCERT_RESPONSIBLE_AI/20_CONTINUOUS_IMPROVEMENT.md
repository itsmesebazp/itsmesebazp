# 20 — Continuous Improvement

**Version:** 1.0

## 1. Monitoring inputs
| Input | Source / job | Cadence |
|---|---|---|
| Law and standard changes | J-08 (EUR-Lex, AI Office, NIST, ISO, Colorado AG rulemaking due before 1 Jan 2027 [S19], state legislatures, MeitY DPDP phases [S22]). Built: `PLATFORM/tools/source_watch.py` (page fingerprints, report lists affected questions and glossary terms); EUR-Lex and ISO by hand (`22_` RB-04a) | Monthly, and before each release |
| Credential-owner changes | IAPP AIGP BoK and handbook; PECB course updates; DPCert (if verified) | Monthly |
| Competitor pricing and products | J-07 | Monthly |
| Reviews and complaints | J-07 + support tickets | Monthly |
| Learner performance | LMS + J-09 item analysis | Monthly |
| Completion, refunds, NPS, corporate feedback | LMS / Stripe / surveys | Monthly |

## 2. Change-control process
1. **Detect:** AI opens a change ticket with the change, source link and date.
2. **Impact:** AI lists affected claim IDs, lessons, items, marketing pages and certificates (version-dependent).
3. **Draft:** AI proposes edits (diff).
4. **Review:** SME approves, rejects or edits. Legal changes affecting claims also go to counsel.
5. **Release:** version bump, effective date, public law-tracker entry, learner notice when outcomes change.
6. **Verify:** QA-01 to QA-04 rerun on changed assets.

## 2a. Upcoming known review points
| Date | Item |
|---|---|
| Before 2027-01-01 | Colorado AG implementing rules; SB 26-189 effective. Update M3/M8 and items 023, 024. |
| On consolidated OJ text availability | Replace secondary-source Art. 4 wording (item 020, CR-03) |
| Unknown | Omnibus high-risk dates [S12]: verify and publish |
| May 2027 (per one source) | India DPDP core provisions [S22]: decide whether to add an India module |

## 3. Experiment log (template)
| ID | Hypothesis | Variant | Metric | Result | Decision |
|---|---|---|---|---|---|
| E-01 | Team pricing shown publicly raises quote requests | Table vs "contact us" | Quote requests / visitor | — | — |
