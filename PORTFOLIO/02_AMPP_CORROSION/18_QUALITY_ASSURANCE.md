# 18 — Quality Assurance

**Version:** 1.0 · **Effective:** 2026-12-03

1. **Source traceability:** every rule in a lesson cites a standard or a register ID; unverified items carry a "verify" flag, which the platform renders visibly.
2. **SME sign-off:** each lesson and item is reviewed by the CIP 3 reviewer, recorded in `data/review_log.csv` (reviewer, date, item IDs, changes).
3. **Item statistics:** after 30 attempts per item, review items with p < 0.3 or p > 0.95 or a negative discrimination.
4. **Error reports:** acknowledged in 1 business day; fixed or flagged in 5.
5. **Quarterly review:** re-check A01/A02 (partner programme), A05/A06 (renewal rules), standards revisions.
6. **Automated tests:** the platform test suite plus a content linter (every module has ≥ 20 items, every LO ≥ 3 items, no `[[?]]` left in "live" status).
