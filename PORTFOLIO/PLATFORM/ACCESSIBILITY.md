# Accessibility check

**Target:** WCAG 2.1 AA (2.2 AA where practical; see 01's source S54).

## Automated check, 2026-12-03
- **Tool:** axe-core 4.10.2 in headless Chromium, rule sets wcag2a, wcag2aa, wcag21a, wcag21aa.
- **Pages (16), each in light and dark mode:** home, both program pages, the three legal pages, sign-in, verify, learner home, a program dashboard, two lessons, two quizzes, the final-assessment page, the admin dashboard.
- **Result:** 1 issue found and fixed. The "Example dashboard" caption on the home page had contrast 4.37:1; it is now 6.27:1. **0 violations after the fix.**

## Browser-driven manual checks, 2026-12-04
Run in headless Chromium (Playwright), with a real learner session on a two-module test program.

| Check | Result |
|---|---|
| **Keyboard only:** sign in link → module 1 quiz → module 2 quiz → final → certificate → exam step, using only Tab, the A–D keys and Enter | **Passes** end to end. Every focused control showed a visible focus ring |
| Focus after "Next question" (Enter) | **Fixed.** Focus stayed on the hidden previous question; it now moves into the new question |
| Bypass blocks (WCAG 2.4.1) | **Fixed.** Added a "Skip to content" link as the first Tab stop on every page |
| **Reflow at 320 px** (= 1280 px at 400% zoom), 15 pages | **Passes.** No page scrolls sideways. On phones the learner sidebar becomes one row of icons that scrolls on its own, which reflow allows for a toolbar |
| **200% zoom** (640 px), 15 pages | **Passes** |
| axe at 320 px, 10 pages | **Fixed 1 issue:** at phone width 3 of 5 sidebar links had no accessible name (their text was `display:none`). Text is now visually hidden but read aloud. 0 violations after |
| axe, light and dark mode, on the new pages (buy, waitlist on program page, exam step, certificate, owner orders, owner exams, owner home) | 0 violations |

## Still needs a person (before launch)
- **Screen-reader pass** with VoiceOver (Mac/iPhone) or NVDA (Windows) on one lesson, one quiz and the certificate. About 30 minutes. Listen for: question number and options read in order, the "answered" count, and the result.
- **Certificate print/PDF** view read by a screen reader.
- Real-device check on one phone (iOS Safari or Android Chrome): text size set to the largest setting.
- Automated and scripted checks catch only part of WCAG failures; this is not a conformance claim. Don't publish "WCAG compliant" until the items above are done.

To rerun: start the app, seed a learner, and run axe over the same pages (script used: a Playwright loop injecting `axe.min.js` from cdnjs).
