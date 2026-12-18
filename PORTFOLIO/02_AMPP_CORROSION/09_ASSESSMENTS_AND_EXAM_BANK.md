# 09 — Assessments & Exam Bank

**Version:** 1.2 (2026-12-03: bank at **160 items, 20 per module**, in `data/question_bank.json`; sources in `data/items/*.py`, batch 2 in `m_fill_to_20.py`. The 7 items earlier flagged VERIFY (blast-grade equivalents, 3 °C dew-point rule, SSPC-PA 2 frequency and level-3 limits, low-voltage holiday threshold) are now **VERIFIED-SECONDARY**; the low-voltage threshold source corrected to ASTM D5162. No item is VERIFIED until SME sign-off) · **Effective:** 2026-12-03

- **Bank target:** at least 20 items per module (160 for P1), each tagged `LO<module>.<n>`, in `data/question_bank.json` with the same schema and tooling as 01 (`tools/add_items.py`, `tools/patch_items.py`).
- **Item types:** single answer, multiple response, numeric calculation (dew point, WFT, spreading rate, DFT averages).
- **Quiz:** 10 items per module drawn evenly across LOs; final 20 items spread across modules; pass mark 75%.
- **Exam-security rule:** items are written from scratch. No item may be based on recalled AMPP exam content. Anyone contributing items signs the no-exam-content declaration (05_ §2). Items resembling known "dump" content [C02] are deleted.
- **Status per item:** BACKGROUND / VERIFY / VERIFIED-SECONDARY, as in 01; no item is VERIFIED until SME sign-off.
- **Practical skills:** not assessed (no instruments online). The certificate says so: "knowledge assessment only".
