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

## Queue build for Dec 17–24 (2026-12-17)
Owner asked for 100 sends a day (Dec 17, 18, 21–24) and to build next week's list ahead. Added **453 queued rows** to `outreach_log.csv` (queue now 513):
- 159 from `level1_il_ca_co_employers.csv` (list `level1_il_ca_co`).
- 182 from Wikidata companies headquartered in New York City, Chicago and Denver (list `wikidata_hq_nyc_chi_den`).
- 112 from Wikidata companies headquartered in other California cities, Boulder and Colorado Springs (list `wikidata_hq_ca_co_il`).

Method: a script opened each company's own website (home, /contact, /careers, /about, /jobs) and kept only an address **printed on that site, on the site's own domain**; the `source` column is the page it was found on. Preference: HR/careers/recruiting addresses, then info/contact/hello, then sales. Dropped: sites that redirect to another company (acquired or renamed), foreign-office and internal-help addresses (privacy, support, verification, helpdesk, press), named people's addresses, duplicates, defunct companies, foreign "(United States)" branch entries, and very small consumer businesses. Headcount is mostly unknown (UNVERIFIED). The draft column sets the approved opening line (S2-CA/IL/CO/NY).

## Staffing firms (2026-12-17)
Owner: "every city has one; lower the size bar." Source: all 10,634 American Staffing Association member listings (americanstaffing.net sitemap; each listing gives the firm's website and office address), deduplicated to 1,172 firms by website, then `tools/harvest.py` for an address printed on the firm's own site. **293 queued** (list `asa_staffing_firms`, draft `S2-US`, the owner-approved national line), firms in every state; branch offices of the same firm count once. ASA membership is the source of the "staffing firm" signal; no partner or affiliation with ASA is claimed.

## Top-up for January (2026-12-30)
Owner-approved: about 500 more so the 100-a-day sends continue past about Jan 13. **379 queued** (queue 755 → 1,134; about 11 business days): S2-CA 214, S2-NY 78, S2-CO 36, S2-IL 28, S2-US 23 (staffing). Sources: Wikidata companies headquartered in CA/NY/IL/CO (with a 50–50,000 headcount, list `wikidata_hq_headcount`; by company type, list `wikidata_hq_state`), the unused rest of `level1_il_ca_co_employers.csv`, and a second pass over the American Staffing Association member firms with more contact pages (`asa_staffing_firms`). About 11,000 company sites scanned with `tools/harvest.py`; then `tools/clean_mx.py` (site and address on the company's own domain, no free-mail, no foreign-office/internal inboxes, MX record checked via dns.google) and a **review of every row by hand**. Dropped by hand: student career-centre addresses at universities, government agencies, film/music/game studios, venture and investment firms, tiny startups and one-person businesses, HR helpdesk / employment-verification / privacy inboxes, foreign parents, defunct or renamed companies, restaurants and shops. `sales@` addresses kept only for a few clearly mid-size firms. Headcount is UNVERIFIED for most `wikidata_hq_state` rows. Short of 500 on purpose: the rest of the hits did not meet the bar.

**Second top-up (2027-01-01, owner: "find 121 more to reach 500"): 122 queued**, all draft **S2-US** (the national line): US companies from Wikidata with 100–5,000 staff (`wikidata_us_headcount`, 34) and US stock-exchange-listed companies up to 20,000 staff (`wikidata_us_listed`, 88), headquarters anywhere in the US. Same checks (own-site address, source logged, MX, hand review; dropped internal HR service-centre inboxes, renamed or defunct companies, foreign parents, firearms makers). Total for the January top-up: **501**; queue now **1,256**.
