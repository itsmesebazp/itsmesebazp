# Accessibility check

**Target:** WCAG 2.1 AA (2.2 AA where practical; see 01's source S54).

## Automated check, 2026-12-03
- **Tool:** axe-core 4.10.2 in headless Chromium, rule sets wcag2a, wcag2aa, wcag21a, wcag21aa.
- **Pages (16), each in light and dark mode:** home, both program pages, the three legal pages, sign-in, verify, learner home, a program dashboard, two lessons, two quizzes, the final-assessment page, the admin dashboard.
- **Result:** 1 issue found and fixed. The "Example dashboard" caption on the home page had contrast 4.37:1; it is now 6.27:1. **0 violations after the fix.**

## Not covered by the automated check (do by hand before launch)
- Keyboard-only run-through: sign in, take a quiz, submit, open the certificate.
- Screen-reader pass (VoiceOver or NVDA) on a lesson and a quiz.
- Zoom to 200% and 400% (reflow) on lessons and quizzes.
- Certificate PDF/print view readable by a screen reader.
- Automated tools catch only part of WCAG failures; the manual items above are still needed.

To rerun: start the app, seed a learner, and run axe over the same pages (script used: a Playwright loop injecting `axe.min.js` from cdnjs).
