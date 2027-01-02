---
name: go-live
description: Take one course from "coming soon" (or a held branch) to live and buyable on learn.equalityconsultation.com - source check, wording check, merge, switch status, tests, push, live page and Buy check, log. Owner-only - run only when the owner has said this course goes live.
disable-model-invocation: true
---

# Go live: one course

Argument: the course slug (e.g. `ai-at-work`), and optionally the branch it was built on.

Going live is an owner-only decision (`CLAUDE.md`, "Owner-only actions"). Before step 1, confirm the owner's go-live words for **this** course are in the conversation or the decision log. If not, stop and ask. Pushing `claude/cool-archimedes-ef3kow` deploys the live site, so every step below happens **before** the push.

## 1. Find the course
- `PORTFOLIO/PLATFORM/programs.json` lists each course folder (`content`). The course is the folder whose `course/program.json` has `"slug": "<slug>"`.
- If it was built on its own branch: `git fetch origin <branch>` and `git merge --no-edit FETCH_HEAD` into `claude/cool-archimedes-ef3kow`. If the merge conflicts, stop and report; don't force anything.
- If the folder isn't in `programs.json` yet, add one line `{"content": "../<folder>"}` in the order the owner wants it shown (ask if unsure).

## 2. Pre-flight checks (stop and report on any failure)
Run `cd PORTFOLIO/PLATFORM && python3 tools/course_check.py <slug>` and have the `course-content-reviewer` agent review the course. Any FAIL or "Must fix" stops the go-live until fixed or the owner explicitly accepts it. The checks below are what they cover:
1. **Sources.** Every legal or factual claim in the course's lessons is in the business's `21_SOURCE_REGISTER.md`, and none it relies on is marked **UNVERIFIED**. A claim seen only in news or law-firm reports gets read at the primary source now (court, regulator, official journal); if that can't be done, tell the owner which claim and why, and don't go live.
2. **Wording.** No "certified", "accredited", "certification" or "approved by" about our own course in `program.json`, lessons, worksheets, question bank or `course/landing.html`:
   `grep -rniE '\b(certified|accredited|certification|approved by)\b' <folder>/course <folder>/site <folder>/data`
   Mentions of other bodies' credentials (e.g. "IAPP's AIGP certification") are fine; anything about our course is not. We issue a Certificate of Completion only.
3. **Main-site contract.** `program.json` still has `slug`, `title`, `summary`, `audience`, `frameworks`, `modules[].title`, `checkout`, `access_period`, `pass_mark`. Don't rename keys. No `equalityconsultation.com` or `www` URLs in it.
4. **Price.** `checkout` (`seat_price_usd`, `tiers`, `min_seats`, `max_online_seats`) matches the price the owner approved (decision log). If no price was approved, stop and ask.
5. **Length.** The course length on the page matches what the current outreach emails promise (templates in `01_…/PROSPECTS.md` and `.claude/skills/outreach-day/SKILL.md`). If they differ, tell the owner; don't change the emails without their OK.
6. **No draft labels.** `version` has no `-draft`, and `status` isn't `draft` (shows "Pilot").

## 3. Switch it on
- In `program.json` set `"status": "live"` (labels: `PLATFORM/app/programs.py` `STATUS_LABELS`; `coming-soon` hides Buy).
- If a test pins the old status (e.g. `tests/test_<course>.py` expecting coming-soon), update it to expect live and add a check that the Buy page loads.
- Run `cd PORTFOLIO/PLATFORM && python3 -m pytest -q`. All must pass. (The pre-push hook runs them again and blocks the push on failure.)

## 4. Commit and push
- One commit: `<Title>: live (owner approved)`, with the commit trailer from the session's system reminder. No model names.
- Push: `for i in 1 2 3 4; do git push -q origin claude/cool-archimedes-ef3kow && break || sleep $((2**i)); done`

## 5. Check the live site (Railway takes about 2–4 minutes)
Poll every 30 s, up to 6 minutes, then:
- `curl -s -o /dev/null -w '%{http_code}' https://learn.equalityconsultation.com/<slug>` is 200.
- The page HTML contains the course title, the prices from step 2.4, "Enrolling now", and no "Pilot", "Coming soon" or "-draft".
- `https://learn.equalityconsultation.com/<slug>/buy` (or the Buy link found on the page) is 200 and shows the seat form.
- Do **not** submit a checkout (it would create a real Stripe session); the owner decided no test purchases.
- If any check fails: report it plainly. Don't revert without the owner's OK unless the page is broken (5xx); then revert the go-live commit, push, and tell the owner.

## 6. Record it
- `CLAUDE.md` Decision log: dated line `<date> · Owner: **<Title> live** … (verified live: page 200, prices, Buy page)`. Update the "Portfolio at a glance" row.
- `PORTFOLIO/CHECKLIST.md` and `PORTFOLIO/OWNER_DECISIONS.md`: mark the go-live item done.
- **Main website:** the course appears there only after the owner runs the main site's `tools/sync.py` on their computer and sets the course live in `tools/site.config.json` (see `OWNER_DECISIONS.md` D15 for the steps). Add that as an owner item; this repo never deploys the main site.
- Commit and push the log.

## 7. Tell the owner
Short: live URL, the prices shown, what was checked, and the one thing they need to do (main-site sync). Mention any claim that was checked at the primary source in step 2.1.
