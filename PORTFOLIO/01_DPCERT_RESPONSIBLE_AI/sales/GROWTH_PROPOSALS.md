# Growth proposals beyond cold email (ALL THREE APPROVED by the owner 2027-01-02)

Why: cold email is our only channel today. These three cost little, and each can be answered with yes / no / change.

## G1. Google Search Console (free, about 10 minutes of the owner's time)
Lets Google find and list the course pages, and shows which searches bring people in.
1. Owner opens search.google.com/search-console, signed in with the Workspace account (Sebastian@mail.equalityconsultation.com).
2. Add property → **URL prefix** → `https://learn.equalityconsultation.com/`.
3. Verification: choose **HTML tag** or **DNS record**. DNS: Google shows a `google-site-verification=…` TXT value; paste it to Claude, who adds it in Cloudflare (we already hold a DNS-edit token; needs the owner's OK for that one record). Then click Verify.
4. Sitemaps → submit `sitemap.xml`. Done. Claude reads nothing from it; the owner checks it monthly (or grants a session access later).

## G2. LinkedIn company page "Equality Consultation" (free; owner creates it, because it needs a personal LinkedIn account)
- Name: Equality Consultation · Tagline: "Compliance and technical training" · Website: https://learn.equalityconsultation.com/?src=linkedin
- About (draft): "Short online courses that help teams use AI safely and stay on the right side of new AI hiring rules. Self-paced, auto-graded, with a Certificate of Completion for every learner. Buy online from one seat."
- One post a week, drafted by Claude, posted by the owner (or a session, if a LinkedIn connector is added). Each post: one fact from our sources, one sentence on why it matters, one link with `?src=linkedin`. First four drafts:
  1. "New York City already requires a bias audit and notice to candidates before AI tools are used in hiring. Does your team know what that notice has to say? AI Literacy for Teams covers it in 2½ hours."
  2. "Your team is already pasting work into AI tools. The most common mistake isn't a bad answer, it's what goes in: client data, contracts, personal details. AI at Work: 2 hours, $49 a person."
  3. "A court sanctioned lawyers who filed a brief with cases an AI chatbot made up (Mata v. Avianca, 2023). The lesson for every team: AI output needs a human check before it leaves the building."
  4. "A tribunal held Air Canada responsible for what its website chatbot told a customer (Moffatt v. Air Canada, 2024). If your AI says it, your company said it."
  Facts 3 and 4 are VERIFIED-PRIMARY in the AI at Work source register (S81, S82); fact 1 is the owner-approved NY email line.
- No "certified/accredited", no partner claims, no follower-buying.

## G3. Staffing-firm referral terms (the S2-US emails already reach ~330 staffing firms)
Staffing firms place people into client companies that use AI hiring tools, so they can refer or resell our courses.
- **Referral (simplest):** the firm shares its own link (`learn.equalityconsultation.com/ai-literacy?src=ref-<firm>`; each order now records this tag). We pay **20% of what the client paid**, once the 14-day refund window has passed, paid monthly. No exclusivity, no minimums.
- **Resale (for firms that want to bundle it):** the firm buys seats for its clients at **25% off list** (10 seats or more, invoiced), and gives them to the client's staff.
- Either one needs a short written agreement the owner signs (Claude drafts it on request). Until it's signed, neither side says "partner".
- Tax: paying US referrers may need a W-9 and a year-end 1099 (threshold UNVERIFIED; ask the accountant before the first payout).
- How it's offered: only in reply to a staffing firm that answers our email (as an extra line in R3), not as a cold pitch. Candidate line: "If your clients ask about this, we also pay a referral fee on any seats they buy through your link."

Owner approved G1, G2 and G3 on 2027-01-02. Agreement draft: `REFERRAL_AGREEMENT.md`. R3 referral line: `README.md`.
