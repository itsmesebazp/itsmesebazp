# Course pages: top-tier rework (review copy)

Screenshots of the new public course pages, taken from a local run on branch `claude/top-tier-course-pages`
(not live). Light mode at 1280 px; light and dark at 390 px (phone).

- `ai-literacy_*`: AI Literacy for Teams (Level 1)
- `ai-governance_*`: Running AI Governance (Level 2)

Locally the contact address shows the app's default; the live site shows whatever `CONTACT_EMAIL` is set to on Railway.

## What changed
- No "Pilot" or "v1.0-draft" labels on public pages (course status set to `live`; the sample certificate and home card show v1.0 / v1.1). Real certificates and in-course pages still carry the full version.
- One course length everywhere, computed by the platform (200 words a minute of lesson text + exercise minutes + 1.5 minutes per quiz and final question): Level 1 = about 2.5 hours (lessons ~1 h, quizzes ~50 min, final ~30 min; 138 min in total). Level 2 = about 8 hours. The same figure is printed on the certificate.
- Every seat price shown, read from the checkout settings (a test checks the page against what checkout charges).
- Module cards: plain-language "what your team will be able to do" points instead of legal-citation chips; citations moved to a small "Sources" panel.
- New sections: who it's for, why now (rules table matching Module 3 and the source register), outcomes, how it works for a team, pricing, FAQ (free seat, certificate meaning, length and access, grading, refunds, data, sign-in, legal advice), and a "Try a free seat" button (email with subject "Free seat").
- Accessibility: axe-core 4.10.2 (WCAG 2.1 A/AA) on all three course pages, light and dark, 1280 and 390 px: 0 violations. No sideways scroll at 390 px.
