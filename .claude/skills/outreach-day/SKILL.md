---
name: outreach-day
description: Run one day of Equality Consultation training outreach - check Gmail, send N short-format emails from the queue, top up the queue with the lead scripts, log, commit. Use for every scheduled outreach run.
disable-model-invocation: true
---

# Outreach day

Arguments: number of new emails to send (default 100).

All paths are relative to `PORTFOLIO/01_DPCERT_RESPONSIBLE_AI/data/leads/`. Rules from `CLAUDE.md` apply: published addresses only, no guesses, no web forms, CAN-SPAM opt-out in every email, never re-email anyone who replied, bounced or opted out.

## 0. Sending window (owner rule, 2026-12-17)
Send outreach and follow-ups **only Mon–Fri, 10:00 AM to 2:00 PM Pacific** (1–5 PM Eastern), so every recipient gets it in business hours. Check `TZ=America/Los_Angeles date` first. Outside the window: send nothing, say so, and leave the rows queued for the next window. No weekend, evening or holiday sends, ever.

## 0b. Daily cap
Count rows in `outreach_log.csv` with today's date and status starting `sent` (F1 follow-ups excluded). If that is already N or more, send nothing and just report. Otherwise send only the difference.

## 1. Check Gmail first (equalityconsultation@gmail.com tools)
- `search_threads` for `after:<yesterday> -in:sent` and `from:mailer-daemon after:<yesterday>`. Read each relevant thread with `get_thread`.
- Mark in `outreach_log.csv`: bounces (`bounced <date> (...)`), blocks, auto-replies (retired inbox, ticket, bot), "no thanks" (`opted out <date>`), real replies (`REPLIED <date>: <one line>`).
- Any real reply goes at the top of the report to the owner. Do not answer it without the owner's OK (draft only).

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
- Subject: `AI in your hiring tools`. From the default send-as (training@).
- HTML body, with the plain-text copy alongside (`body`):
  `Hi {Company} team,` / `{opening line for the row's draft}` / `Does your recruiting team know what to look for? Our 2½-hour course shows them.` / `<a href="https://learn.equalityconsultation.com/ai-literacy">See the course</a>` (plain text: `See the course: https://learn.equalityconsultation.com/ai-literacy`) / `Want a free seat to try it?` / signature.
- Opening lines (owner approved; draft column): S2-CA, S2-IL, S2-CO, S2-NY, S2-US: exact wording in `../../PROSPECTS.md` §3 and the `CLAUDE.md` decision log.
- Signature, phone and postal address: **copy them from the most recent sent outreach email in Gmail** (`in:sent subject:"AI in your hiring tools"`). They are never stored in this repo.
- Use the company name as written on its site (drop "(company)", ", Inc." etc.).
- Stop at N. Set each row to `date=<today>`, `status=sent`.

## 4. Finish
- One dated line in the `CLAUDE.md` decision log (sent, replies, bounces, queue left).
- `git add -A && git commit` (trailer per the session) and push to `claude/cool-archimedes-ef3kow`.
- Short report to the owner: replies first, then counts.
