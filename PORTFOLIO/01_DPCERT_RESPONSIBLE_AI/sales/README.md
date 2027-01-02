# Sales kit (Running AI Governance)

| File | What it is | Use |
|---|---|---|
| `SALES_SHEET.html` | One-page sales sheet. Prices confirmed by the owner 2026-12-04 (basis: `../reports/AI governance training seat pricing.md`). Placeholders: contact email, website, postal address | Open in a browser → Print → Save as PDF (one Letter page; the draft banner doesn't print). Fill the placeholders before sending |
| `SAMPLE_COMPLETION_REPORT.html` | The completion report a customer's admin gets, filled with a **fictional** company (marked SAMPLE) | Attach to a reply, or open and "Print → Save as PDF". Regenerate after course changes: `cd PLATFORM && python3 tools/demo_seat.py sample --program ai-governance --out ../01_DPCERT_RESPONSIBLE_AI/sales/SAMPLE_COMPLETION_REPORT.html` |

## Free review seat for a prospect (after they say yes)
The platform is live, so use the **owner console** (it works from a cloud session; no server access needed). Only for someone who asked for a seat in reply to an approved email.
1. **Owner does this** (a cloud session can't read the owner key): owner console at learn.equalityconsultation.com/owner → "Create company": company `<Company> (review)`, admin email = the address that replied, **1 seat**, program = the course they asked about (`ai-literacy` for the HR email, `ai-at-work` for the "Your team and AI" email; both if they're unsure). Same as `POST /owner/companies` with the owner key (key is a Railway variable; never paste it in chat or the repo).
2. The platform emails the admin their dashboard link automatically (Resend, from learn@). Check `/owner/emails` shows `sent`.
3. Reply in the prospect's thread with R1 below (standing approval). Send R1 only after the seat exists, or the link email won't arrive.
4. Mark the row in `data/leads/outreach_log.csv`: `REPLIED <date>: yes; review seat <course>`.
5. Seven days later, one check-in (R2). If they buy, add paid seats to the same company in the owner console (keeps their progress). If not, nothing more: access ends after 12 months.
(Old route, still works on a machine with the database: `python3 tools/demo_seat.py create ...`, which prints links and sends no email.)

## Reply drafts (APPROVED by the owner 2026-12-30; standing approval to send them)
Same signature, postal address and "no thanks" line as the outreach emails. Plain, friendly, short. Never "certified"/"accredited".

**{price line}** (use the one for the course they're asking about; must match checkout):
- AI at Work: "$49 each, $39 each for 10–49 people and $29 each for 50 or more" (from 2027-01-02)
- AI Literacy for Teams: "$129 each, $99 each for 5–24 people and $79 each for 25 or more"
- Running AI Governance: "$595 each for 1–4 people, $495 each for 5–9, $445 each for 10–24 and $395 each for 25 or more"

**R1: they said yes**
> Hi {Name}, done. You'll get an email from learn@equalityconsultation.com with your sign-in link (check spam if it isn't there in a few minutes). The course takes about {2½ hours / 2 hours}, and you can stop and pick up any time. When you finish, you'll see exactly what your team would get, including the Certificate of Completion and the admin report. Any questions, just reply here.

**R2: 7-day check-in (once)**
> Hi {Name}, how is the course going? If it fits your team, seats are {price line}, and you can buy them here: {course link}/buy. Happy to send a quote instead if that's easier.

**R3: price or details question**
> Hi {Name}, thanks for asking. {Course} is {price line}, with 12 months' access and a Certificate of Completion for each person who passes. You can see the full outline here: {course link}. Want a free seat to look it over first?

**R3, staffing firms only (owner approved G3, 2027-01-02):** add one line before the last question: "If your clients ask about this, we also pay a referral fee on any seats they buy through your link." If they ask for details, reply with the terms in `REFERRAL_AGREEMENT.md` §1 and tell the owner (the agreement is signed before any link is issued).

**R4: wrong person / "send to X"**
> Thanks, {Name}, appreciated. I'll reach out to {X} directly and won't email you about this again.
(Only email X if the reply names them and their address; log the new row with source "referred by {Name}".)

**R5: not now**
> Understood, thanks for letting me know. I won't follow up. If AI training comes up later, the course is here: {course link}.
(Mark `opted out <date> (not now)`; never email again.)

**"no thanks" / unsubscribe:** no reply needed. Mark `opted out <date>` the same day.

## What the report says, and doesn't
It says what training each person completed, with signed, verifiable certificate IDs, and that it **can be filed as a record** of training measures (ISO/IEC 42001 cl. 7.2/7.3; EU AI Act Art. 4). It says plainly that it is **not** a certification and does not by itself show compliance (claims rule).
