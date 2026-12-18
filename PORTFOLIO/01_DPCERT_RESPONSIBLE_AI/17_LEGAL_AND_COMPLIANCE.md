# 17 — Legal & Compliance Register

**Version:** 1.0 · **Counsel review:** not yet obtained (required before Level 4)

## 1. Compliance register
| ID | Area | Requirement / risk | Control | Owner | Status |
|---|---|---|---|---|---|
| L-01 | Business registration | Entity, EIN, state registrations; sales-tax / VAT on digital courses (EU VAT OSS for EU consumers) | Formation + Stripe Tax | Human | Open |
| L-02 | Insurance | Professional liability / E&O (training content mistaken for legal advice), cyber, general liability. Bonding: none identified for online CE (state private-postsecondary rules **UNVERIFIED**; check if selling to individuals in states that regulate occupational schools) | Broker quotes | Human | Open |
| L-03 | Trademark | Clear our brand; avoid "Responsible AI Foundation"/"RAIF" (in use by others [S04]); nominative use of AIGP/IAPP/PECB/ISO marks only [S53] | Search + counsel | Human | Open |
| L-04 | Copyright | No reproduction of ISO/IEC text or IAPP/PECB/DPCert materials; EU/US law may be quoted with attribution; original diagrams | Writer declaration; QA check | SME | Policy set |
| L-05 | Unauthorised practice of law | Training is general education, not legal advice | Disclaimers; tutor refusal rules; clinic script | SME | Policy set |
| L-06 | Student privacy | GDPR/UK GDPR for EU/UK learners; US state privacy laws; FERPA generally N/A (not a federally funded institution, **verify**) | Privacy notice, DPA with LMS/CRM, retention schedule | Human | Draft |
| L-07 | Employer reporting | Sharing learner progress with employer requires notice to learner | Notice at enrolment for corporate seats | Product | Designed |
| L-08 | Payments | PCI handled by Stripe (SAQ A) | Hosted checkout only | Tech | Designed |
| L-09 | Consumer protection / refunds | FTC Act §5 (truthful claims); EU Consumer Rights Directive withdrawal for digital content | Refund policy (`15_`), counsel wording | Human | Draft |
| L-10 | Accessibility | ADA Title III risk for US sites; target WCAG 2.2 AA [S54] | Audit before launch | Tech | Open |
| L-11 | Marketing law | CAN-SPAM [S50], TCPA [S51], ePrivacy/PECR [S52] | Gates in `11_` §5 | Human | Designed |
| L-12 | Exam security | No live exam items; follow PECB exam rules for P4 | Bank policy (`09_` §5) | SME | Policy set |
| L-13 | Records retention | Learner records 7 y (assumption); marketing 24 m inactive | Retention jobs | Tech | Designed |
| L-14 | AI use in our own product | We are a *deployer* of the tutor/support AI. Art. 50 disclosure that learners are interacting with AI. Not high-risk unless used to determine access/admission or evaluate learning outcomes in a way captured by Annex III point 3 (**SME to assess**: our final exam is not AI-graded) | Tutor disclosure; no AI grading of final decisions | SME | Open |
| L-15 | Partner agreements | No DPCert/PECB/IAPP claims until signed | Claims register | Human | Enforced |

## 2. Claims Register (website, ads, outreach, certificates)
| ID | Claim | Allowed? | Condition |
|---|---|---|---|
| CR-01 | "Certificate of Completion" | ✅ | Always with the non-certification statement |
| CR-02 | "Certified", "certification", "credential", "accredited" about P1/P2/P3 | ❌ | Never (until E2659 accreditation granted for a specific programme) |
| CR-03 | "Designed to support AI literacy measures under Article 4 of the EU AI Act" | ✅ | After SME confirms amended wording [S11] |
| CR-04 | "Makes you compliant with the EU AI Act" / "AI Act certified" | ❌ | Never |
| CR-05 | "Practice tests for the IAPP AIGP exam" | ✅ | With "independent; not affiliated with or endorsed by the IAPP; AIGP is an IAPP trademark". Never "AIGP training" or "official": IAPP says only its Official Training Partners deliver IAPP certification training (iapp.org/train). |
| CR-06 | "Pass guarantee" / "guaranteed to pass" | ❌ | Never |
| CR-07 | "Official", "authorised" or "approved" training provider (any body) | ❌ | Only after written approval on file and approved wording |
| CR-08 | "PECB Partner" / PECB logos | ❌ → ✅ | Only after the Partner Agreement is signed; follow its brand rules |
| CR-09 | Anything about DPCert / RAIF | ❌ | Until DPCert verified and an agreement signed |
| CR-10 | "CPE eligible" for IAPP holders | ❌ | Until IAPP CPE rules verified for our course type |
| CR-11 | "Updated for the 2026 AI Act amendments and Colorado SB 26-189" | ✅ | Only while true; tied to the law-tracker date |
| CR-12 | Market statistics (e.g. "+81% hiring growth") | ⚠️ | Only with named source and date; never unverified estimates (S42) |
| CR-13 | Testimonials | ⚠️ | Real, consented, typical-results disclosure (FTC Endorsement Guides) |

## 3. Non-negotiables (handoff §14)
No AI system may change accreditation scope, pass marks, exam standards or certification decisions. These require a recorded human decision (`18_` QA-05, QA-07).
