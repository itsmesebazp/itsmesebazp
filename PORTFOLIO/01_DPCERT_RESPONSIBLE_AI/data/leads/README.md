# Lead lists (built 2026-12-06; nothing contacted)

| File | Rows | For | Source (S76) |
|---|---|---|---|
| `level1_il_ca_co_employers.csv` | 2,064 (CA 1,490 · IL 417 · CO 157) | Level 1, state drafts D-CA / D-IL / D-CO | Wikipedia "Companies based in …" categories for IL, CO and CA cities; Wikidata for website and headcount. Defunct/dissolved and no-website entries removed |
| `level2_iso42001_companies.csv` | 333 (147 flagged likely US) | Level 2, Drafts A2 / C | iso42k.com directory + iso42001guide.com CSV |
| `hiring_ai_ll144_audits.csv` | 71 (57 vendors · 14 employers) | Partners (hiring-tool vendors) and Level 1 seats (employers) | ACLU/NYCLU NYC Local Law 144 bias-audit tracker |

**Before any email** (claims and CAN-SPAM rules in `PROSPECTS.md` §3):
1. Confirm the signal on the company's own site (still in business, still headquartered or hiring in the state, still holds the 42001 certificate). "Likely US" and vendor/employer labels are our judgment.
2. Fill `contact_route` with a published business route (role address, contact page, or a named person's business email from a contact-data tool). **No guessed emails.** Only 148 rows have a Wikidata headcount; the rest need a size check.
3. Start with the warm-up limits in `PROSPECTS.md` (about 20–50 a day) and mark `status`.

Named contacts: **owner decided 2026-12-11**: first 2 weeks use company contact pages and manual lookups only; then 1 month of Apollo Basic (monthly, cancel after) for named contacts on the rows that showed signal. No annual plan.

## Level 2 enrichment (2026-12-06)
`website` and `employees_wikidata` in `level2_iso42001_companies.csv` come from automatic Wikidata name matches for the 147 "likely US" rows: 61 have a website, 18 a headcount. **UNVERIFIED**: matching by name can pick the wrong organisation, and some sites are former names (Dayforce shows ceridian.com, Vercel shows zeit.co). Three obvious mismatches were cleared (3E, SOCi, Tekion). Open the site and confirm it is the same company before using it.
