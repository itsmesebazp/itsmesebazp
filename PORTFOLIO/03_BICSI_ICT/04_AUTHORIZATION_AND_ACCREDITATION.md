# 04 — Authorization & Accreditation

**Version:** 1.0 · **Effective:** 2026-12-03 · Nothing is submitted or paid without owner approval.

## 1. Pathways
| Path | Status | Evidence | Cost | Next step |
|---|---|---|---|---|
| **A. BICSI CEC Provider (non-manufacturer), per course** | **OPEN; recommended** | A01–A08 | Fee per course, unpublished [A03] | Get the fee schedule (§5), then submit course 1 |
| B. BICSI Authorized Training Facility / ADTP (licensed BICSI curriculum) | HOLD: classroom/lab, BICSI Certified Trainer, BICSI manuals only | A12 | UNVERIFIED | Revisit in year 2 |
| C. Individual CEC route (learner submits our certificate) | Fallback: a credential holder can submit a non-recognised course through the Individual CEC Application [A06] | A06 | Learner's effort | Mention in FAQ before recognition |
| D. Own Certificate of Completion | Available now | — | none | Used for every course |

## 2. What each application needs [A02, A05, A07]
1. An agenda with module timings, knowledge checks and breaks. CECs count instruction time only, rounded down to 0.25.
2. A sample certificate showing course title, CECs, BICSI Event ID (placeholder), typed name and completion date.
3. The final course content with standards editions dated.
4. Evidence that the course is interactive: our knowledge checks and module quizzes with feedback.
5. A vendor-neutral, non-promotional statement.

**BICSI answers (2026-12-04, A02b):** seat time comes from a timed agenda for the whole course; the certificate must clearly show the BICSI Course ID and CEC value (issued after recognition); our verification link and QR code are fine. The fee schedule was not attached: ask again when courses are chosen.

## 3. Platform changes needed
- `program.json` gets `cecs` and `bicsi_event_id`, printed on the certificate (about half a day of work).
- Completion gating already exists (all modules plus the final). BICSI requires that credit be denied to people who don't complete [A07].
- Audit access: a free audit seat for BICSI on request.
- A version lock: any content change after approval needs re-review [A05, A07]. Add a check that warns if a recognised program's lesson hash changes.

## 4. Claims
| Allowed (after approval) | Never |
|---|---|
| "BICSI CEC Recognized — N CECs", the BICSI CEC Provider logo | "BICSI approved/endorsed/accredited course", "BICSI certification", RCDD in a product name |
| Before approval: "Submitted for BICSI CEC recognition" only if true; otherwise nothing | Marketing CEC value before recognition [A07] |

## 5. Enquiry: saved as a Gmail draft 2026-12-03, NOT sent (owner must approve). Final draft text is fuller than below and, after the owner's note that courses are not decided, names no specific topics.
> **To:** CECProviderApp@bicsi.org
> **Subject:** CEC Provider fee schedule and online self-paced course questions
>
> Hello, we are Equality Consultation, a non-manufacturer online training provider. We plan to submit vendor-neutral, self-paced ICT courses (2–4 hours each, with knowledge checks and a final assessment) for BICSI CEC recognition. Could you please send the current CEC Provider Fee Schedule, and confirm: (1) whether self-paced courses must have any minimum seat time or time tracking; (2) whether one application can cover a course delivered in several short modules; (3) how the BICSI Event ID should appear on an automatically generated certificate. Thank you. Sebastian Perez, Equality Consultation, equalityconsultation@gmail.com
