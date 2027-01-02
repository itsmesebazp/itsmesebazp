# Marketing plan: business 01 (as of 2026-12-31)

Goal: first paying customer, then a repeatable weekly flow of team orders. Everything below is either **running** (already set up), **ready** (built, starts on a date), or **candidate** (needs the owner's yes). Figures marked UNVERIFIED are planning assumptions, not facts; the visit report replaces them with our own numbers within about two weeks.

## 1. The funnel and how we measure it
| Step | Where it's counted |
|---|---|
| Email sent | `data/leads/outreach_log.csv` (status `sent <date>`) |
| Clicked through to a course page | learn.equalityconsultation.com/owner/visits → "By source: email" (links carry `?src=email`, follow-ups `?src=followup`) |
| Opened the Buy page | /owner/visits → "By page: /ai-literacy/buy" etc. |
| Started / paid checkout | /owner/visits → "Checkouts started / Paid"; /owner/orders |
| Replied "yes" (free seat) | Routine summary: "SEAT NEEDED" |
| Free seat → paid | outreach_log status + /owner/orders |

**Weekly check (Fridays):** visits from email ÷ emails sent (click rate), Buy-page views, checkouts, replies. If click rate is under about 1% after 500 sends (UNVERIFIED benchmark), change the subject line or opening first; if clicks are fine but no Buy-page views, change the course page; if Buy-page views but no checkouts, look at price/terms.

## 2. Channels, in priority order
1. **Cold email, 100 a day (running from Mon Jan 4).** Approved S2-B (HR/staffing angle, both courses) and S4-B (AI at Work). One follow-up (F1-B), approved replies R1–R5. Queue 755 + ~500 being added. Domain health rules: own-site addresses only, no free-mail, stop above ~3% bounces.
2. **Free review seat → paid (ready).** Every "yes" gets one free seat (owner creates it in the console), R1, then the R2 check-in with prices after 7 days. This is the main conversion path, so speed matters: create seats the same day.
3. **Self-serve buying (running).** All three courses can be bought on the site by card; Running AI Governance now from 1 seat ($595) as well as team tiers.
4. **Search (running, slow).** Sitemap and robots.txt live since 2026-12-31; the course pages already carry structured course data. Candidate: submit the sitemap in Google Search Console (owner signs in with Google; 5 minutes).
5. **LinkedIn company page (candidate, owner).** Post the same three facts the emails use (NYC bias-audit law, Colorado's 2027 rules, EU AI Act Art. 4 staff-training duty) once a week; every post links a course page with `?src=linkedin`.
6. **Staffing firms as resellers (candidate).** Staffing firms already get the S2-US email; for any that reply, offer a referral or resale arrangement (terms = owner to decide; no agreement, no partner claims).

## 3. Message and offer (approved; don't change without the owner)
- Problem first, in one line (AI is already in their hiring tools and inbox), one clickable link, one ask ("Reply 'yes' for a free seat").
- Certificate of Completion only; never "certified" or "accredited".
- Prices: AI Literacy for Teams $129 / $99 (5–24) / $79 (25+); AI at Work $49 (1–9) / $39 (10–49) / $29 (50–499) from 2027-01-02; Running AI Governance $595 (1–4) / $495 / $445 / $395, quote for 50+.

## 4. Timeline
| When | What |
|---|---|
| Mon Jan 4 | First 100 + F1 follow-ups to Dec 11–12 sends |
| Fri Jan 8 | First weekly check of /owner/visits (about 500 sends) |
| Mon Jan 11 | AI business Autopilot starts (100 a day, same domain): watch bounces on both |
| Jan 14 | Colorado AG rules take effect: a dated, true hook for the S2 emails (wording change = owner to approve) |
| ~Jan 18 | Queue runs out unless the top-up session adds the ~500 rows; then owner decides next lists |

## 5. Owner to decide
- Search Console sign-up (candidate 4), LinkedIn page (5), reseller terms (6): ready-to-approve details in `sales/GROWTH_PROPOSALS.md` (G1–G3).
- A second follow-up (F2) 14 days after the first: currently "one follow-up only, ever" (owner rule); not proposed unless the numbers say so.

## Email test plan (owner approved 2027-01-02)
Why: 179 December emails, 0 real replies. December mail lacked DKIM (likely spam), and half the queue goes to inboxes that don't buy training. Fix targeting and delivery first, then test wording one change at a time.
- **Order:** `data/leads/tools/next_batch.py` sends buyer inboxes first (HR, talent, recruiting, people: 232 rows, about 2½ days), then general inboxes (info@, contact@: 723), then job-applicant inboxes (careers@, jobs@: 301) last.
- **Test 1 (from Jan 4): price line.** Each day's 100 alternate P (with "$49 a person (less for bigger teams)") and N (without). Links tagged `?src=email-p` / `?src=email-n`; log status `sent; variant P/N`.
- **Read it:** Friday review. Clicks per variant at learn.…/owner/visits (by source), replies and "yes" per variant in `outreach_log.csv`. After about 500 sends (250 per arm), keep the winner; a tie keeps P (the price helps buyers who click). Then Test 2: subject line.
- **Stop rule:** if 500 well-aimed, signed sends bring 0 replies and fewer than 5 course-page clicks in total, stop adding volume and change the offer (owner to decide), e.g. one course per email, or a free 15-minute team demo.
- **Not email only:** staffing-firm referral terms, LinkedIn company page, Google Search Console (owner to decide; §5).
