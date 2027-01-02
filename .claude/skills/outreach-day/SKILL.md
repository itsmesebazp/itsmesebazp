---
name: outreach-day
description: Run one day of Equality Consultation training outreach - check Gmail, send N short-format emails from the queue, top up the queue with the lead scripts, log, commit. Use for every scheduled outreach run.
disable-model-invocation: true
---

# Outreach day

Arguments: number of new emails to send (default 100).

All paths are relative to `PORTFOLIO/01_DPCERT_RESPONSIBLE_AI/data/leads/`. Rules from `CLAUDE.md` apply: published addresses only, no guesses, no web forms, CAN-SPAM opt-out in every email, never re-email anyone who replied, bounced or opted out.

**Do-not-send (owner, 2026-12-30):** never email any row whose status starts with `bounced`, `blocked`, `opted out` or `REPLIED`, nor any address that ever bounced from this domain (e.g. info@softjourn.com, sales@centrical.com, info@focuspartners.com, contact@orolabs.ai, info@pmc.com, team@surgehq.ai). **Skip free-mail addresses** (gmail, yahoo, aol, icloud, hotmail, outlook, live, msn, me, ymail, comcast, att): mark the row `skip (free-mail)`. **Bounce stop:** after each ~25 sends, check the mailbox for bounces/blocks from today's sends; if more than about 3% of today's sends bounced or were blocked, stop for the day, leave the rest queued and report it. Both businesses send from equalityconsultation.com, so bounces on either side hurt both.

## 0. Sending window (owner rule, 2026-12-17)
Send outreach and follow-ups **only Mon–Fri, 10:00 AM to 2:00 PM Pacific** (1–5 PM Eastern), so every recipient gets it in business hours. Check `TZ=America/Los_Angeles date` first. Outside the window: send nothing, say so, and leave the rows queued for the next window. No weekend, evening or holiday sends, ever.

## 0b. Daily cap
Count rows in `outreach_log.csv` with today's date and status starting `sent` (F1 follow-ups excluded). If that is already N or more, send nothing and just report. Otherwise send only the difference.

## 1. Check Gmail first (one mailbox)
All outreach mail lives in ONE Google Workspace mailbox, Sebastian@mail.equalityconsultation.com (Gmail connector whose account address is that mailbox). equalityconsultation@gmail.com was converted into it on 2026-12-29, so the December sends (as training@), their bounces and replies are all there; training@, hello@ etc. arrive there too. Send and check only with that connector.
- `search_threads` for `after:<yesterday> -in:sent` and `from:mailer-daemon after:<yesterday>`. Read each relevant thread with `get_thread`.
- Mark in `outreach_log.csv`: bounces (`bounced <date> (...)`), blocks, auto-replies (retired inbox, ticket, bot), "no thanks" (`opted out <date>`), real replies (`REPLIED <date>: <one line>`).
- Any real reply goes at the top of the report to the owner. Do not answer it without the owner's OK (draft only).

## 1b. Answer replies (owner approved R1–R5 on 2026-12-30)
Use the drafts in `PORTFOLIO/01_DPCERT_RESPONSIBLE_AI/sales/README.md` ("Reply drafts"), in the prospect's thread, with the same signature, postal address and "no thanks" line. Answer only real human replies, inside the sending window, once each.
- Price or details question → R3 (staffing firms, i.e. draft S2-US rows from the ASA list or any recruiting/staffing company: R3 with the referral line, see sales/README.md). Wrong person, with a named address → R4 (then a new queued row, source "referred by {Name}"). Not now → R5 and mark `opted out`. "no thanks" → no reply, mark `opted out`.
- **"Yes" (wants a free seat)** → do NOT send R1 yet: a cloud run can't create the seat. Put it at the very top of the summary: "SEAT NEEDED: {Company}, {address}, course {ai-literacy|ai-at-work}". The owner creates the seat in the owner console, then a session sends R1. Mark the row `REPLIED <date>: yes; seat pending`.
- Anything else (complaint, legal, odd question) → don't answer; report it at the top.
- Log every reply sent: `REPLIED <date>: <type>; R<n> sent`.

## 2. Top up the queue if fewer than N rows are `queued`
Run the scripts (cheap; no browsing in model turns):
```
cd PORTFOLIO/01_DPCERT_RESPONSIBLE_AI/data/leads
python3 -I tools/sparql.py /tmp/more.csv            # or tools/asa.py for staffing firms
python3 -I tools/harvest.py /tmp/more.csv outreach_log.csv /tmp/found.csv
python3 -I tools/filt.py /tmp/found.csv /tmp/kept.csv
python3 -I tools/addq.py /tmp/kept.csv outreach_log.csv <list-name>
```
Then skim the new rows and drop obvious poor fits (micro shops, defunct, wrong company).

## 3. Send
**Pick the rows with the script (owner, 2027-01-02: buyers first + A/B test):**
```
python3 -I PORTFOLIO/01_DPCERT_RESPONSIBLE_AI/data/leads/tools/next_batch.py PORTFOLIO/01_DPCERT_RESPONSIBLE_AI/data/leads/outreach_log.csv <N>
```
It lists today's rows in order: tier 1 (HR/talent/recruiting/people inboxes), then tier 2 (info@, contact@ ...), then tier 3 (careers@, jobs@ and other job-applicant inboxes, last). Send in that order; don't reorder. Each row has a **variant**:
- **P** = the email exactly as below (with the $49 price sentence). Every course link ends `?src=email-p` (not `?src=email-{p|n}`).
- **N** = the same email **without** the price sentence: S2 line ends "…gets them using AI safely in 2 hours." and S4 drops "It's $49 a person, less for bigger teams." Every course link ends `?src=email-n`.
Log status `sent; variant P` or `sent; variant N` (the daily cap counts both). Plain-text copies use the same tagged addresses. The test runs until the owner picks a winner (Friday review: clicks per variant in learn.equalityconsultation.com/owner/visits, replies per variant in the log).

Both AI courses go in the same email, in the friendly, bold voice (owner approved S2-B and S4-B 2026-12-20; AI at Work $49 price wording approved 2027-01-02). Prices in the emails must match checkout: if AI at Work's price changes, stop and report instead of sending the old price. Send with the **Workspace mailbox's** `send_message` (Sebastian@mail.equalityconsultation.com), never the equalityconsultation@gmail.com tools. If the Workspace connector is missing, send nothing and report it. HTML body, with the plain-text copy alongside (`body`).
- **S2 rows (draft S2-CA, S2-IL, S2-CO, S2-NY, S2-US, and every older HR row):** subject `AI in your hiring tools`. Body:
  `Hi {Company} team,` / `{opening line for the row's draft}` / `Your recruiters need to know what to look for, and this is the fastest way to get there: a 2½-hour online course they can finish this week.` / `<a href="https://learn.equalityconsultation.com/ai-literacy?src=email-{p|n}">See the course</a>` / `Everyone else on your team? <a href="https://learn.equalityconsultation.com/ai-at-work?src=email-{p|n}">AI at Work</a> gets them using AI safely in 2 hours, for $49 a person (less for bigger teams).` / `Reply "yes" and we'll set you up with a free seat.` / signature.
  Plain text: `See the course: https://learn.equalityconsultation.com/ai-literacy?src=email-{p|n}` and `AI at Work: https://learn.equalityconsultation.com/ai-at-work?src=email-{p|n}`.
- **S4 rows (draft S4):** subject `Your team and AI`. Body:
  `Hi {Company} team,` / `Your people are already using AI for email, documents and meetings. The real question: are they using it right? Our 2-hour online course shows them what AI gets wrong and what never to paste in, with a Certificate of Completion for each person. It's $49 a person, less for bigger teams.` / `<a href="https://learn.equalityconsultation.com/ai-at-work?src=email-{p|n}">See the course</a>` (plain text: `See the course: https://learn.equalityconsultation.com/ai-at-work?src=email-{p|n}`) / `Reply "yes" and the free seat is yours.` / signature.
  S4 is for companies with no hiring or HR angle. All rows queued before 2026-12-21 stay S2. When a top-up adds companies from a general (not HR, not staffing) list, set their draft to `S4`.
- **Follow-up F1-B** (once, 7 days after; wording in the routine prompt and `../../PROSPECTS.md` §3) names both courses. Reply in the original thread (`search_threads in:sent to:<address>`, then `replyThreadId`), December sends included: they are in the same mailbox.
- Voice: friendly, confident, direct. Never add false urgency or scarcity, hype claims, celebrity names, or "certified/accredited".
- Course lengths: AI Literacy for Teams (HR) is **2½-hour**; AI at Work is **2-hour**. Never swap them.
- Opening lines (owner approved; draft column): S2-CA, S2-IL, S2-CO, S2-NY, S2-US: exact wording in `../../PROSPECTS.md` §3 and the `CLAUDE.md` decision log.
- Signature, phone and postal address: **copy them from the most recent sent outreach email** (`in:sent subject:"AI in your hiring tools"`, for S4 rows too). They are never stored in this repo.
- Use the company name as written on its site (drop "(company)", ", Inc." etc.).
- Stop at N. Set each row to `date=<today>`, `status=sent; variant P` or `sent; variant N`.

## 4. Finish
- One dated line in the `CLAUDE.md` decision log (sent, replies, bounces, queue left).
- `git add -A && git commit` (trailer per the session) and push to `claude/cool-archimedes-ef3kow`.
- Short report to the owner: replies first, then counts.
