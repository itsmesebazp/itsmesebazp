# Sales kit (AI Governance Practitioner)

| File | What it is | Use |
|---|---|---|
| `SALES_SHEET.html` | One-page sales sheet. **Prices are a proposal, not confirmed** (basis: `../reports/AI governance training seat pricing.md`). Placeholders: contact email, website, postal address | Open in a browser → Print → Save as PDF (one Letter page; the draft banner doesn't print). Only send once the owner confirms prices and the placeholders are filled |
| `SAMPLE_COMPLETION_REPORT.html` | The completion report a customer's admin gets, filled with a **fictional** company (marked SAMPLE) | Attach to a reply, or open and "Print → Save as PDF". Regenerate after course changes: `cd PLATFORM && python3 tools/demo_seat.py sample --program ai-governance --out ../01_DPCERT_RESPONSIBLE_AI/sales/SAMPLE_COMPLETION_REPORT.html` |

## Free review seat for a prospect (after they say yes)
Only once the platform is deployed (owner action) and the prospect has asked for a seat in reply to an approved email.
1. On the server: `python3 tools/demo_seat.py create --company "<Company>" --admin-email <their address> --learner "<Name> <their address>" --program ai-governance`
2. The tool prints two sign-in links (admin dashboard and learner) and **sends no email**. Paste them into your reply. Each link signs the person straight in, so send it only to them.
3. The company shows in the owner console as "<Company> (review)". The reviewer gets the full course and, if they pass, a real Certificate of Completion.
4. Follow up after 7 days. If they buy, add seats to the same company in the owner console (keeps their progress). If not, leave it: access ends with the 12-month period.

## What the report says, and doesn't
It says what training each person completed, with signed, verifiable certificate IDs, and that it **can be filed as a record** of training measures (ISO/IEC 42001 cl. 7.2/7.3; EU AI Act Art. 4). It says plainly that it is **not** a certification and does not by itself show compliance (claims rule).
