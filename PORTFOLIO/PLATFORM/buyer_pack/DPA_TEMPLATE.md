# Data Processing Agreement (template)

**Status:** DRAFT TEMPLATE for owner and lawyer review. Not for signature until approved. Bracketed items are filled in per customer or still to be confirmed by the owner. This template is written for a business customer buying team seats, where the customer decides which employees to enrol (customer = controller, we = processor).

---

**Between** [Customer legal name], [address] ("**Customer**")
**and** [Company legal name, to confirm], trading as Equality Consultation, [address] ("**Provider**").

This DPA forms part of the agreement for online training seats between the parties (the "**Agreement**").

## 1. Roles and scope
1.1 For personal data of the Customer's learners and administrators that the Provider processes to deliver the training (the "**Customer Data**"), the Customer is the controller (or "business") and the Provider is the processor (or "service provider").
1.2 The Provider is an independent controller only for (a) certificate verification records, which it keeps so that certificates stay verifiable, and (b) its own billing and legal records.

## 2. Details of processing
| | |
|---|---|
| Subject matter and purpose | Providing self-paced online courses, grading assessments, issuing and verifying Certificates of Completion, and reporting progress to the Customer's administrator |
| Duration | The term of the Agreement plus the retention period in §8 |
| Data subjects | Customer's employees and contractors enrolled as learners; Customer's administrators |
| Categories of data | Name; work email; organisation; course progress, answers, scores and dates; certificate ID; technical logs (IP address, browser) |
| Special categories | None |
| Frequency | Continuous during the term |

## 3. Provider's obligations
The Provider will:
a) process Customer Data only on the Customer's documented instructions (the Agreement and this DPA are the instructions), unless the law requires otherwise;
b) ensure that anyone authorised to process Customer Data is bound by confidentiality;
c) apply the technical and organisational measures in Annex 1;
d) not sell or share Customer Data, and not use it for any purpose other than providing the service (including for the purposes of the California Consumer Privacy Act, as amended);
e) help the Customer respond to data-subject requests and meet its security, breach-notification and impact-assessment obligations, taking into account the nature of the processing;
f) make available the information needed to demonstrate compliance with this DPA, and allow for reasonable audits, normally by sharing written answers and documentation once a year at no charge;
g) tell the Customer if it believes an instruction breaks applicable data protection law.

## 4. Sub-processors
4.1 The Customer authorises the sub-processors listed in Annex 2.
4.2 The Provider will give at least [30] days' notice of a new sub-processor. The Customer may object on reasonable data-protection grounds; if the parties can't resolve the objection, the Customer may terminate the affected seats and receive a pro-rata refund.
4.3 The Provider imposes data-protection terms on each sub-processor that are no less protective than this DPA and remains responsible for them.

## 5. Personal data breaches
The Provider will notify the Customer without undue delay, and in any case within [72] hours, after becoming aware of a breach affecting Customer Data, with the information the Customer reasonably needs to meet its own obligations.

## 6. International transfers
Customer Data is processed in the United States. Where the EU GDPR or UK GDPR applies to the transfer, the parties incorporate the EU Standard Contractual Clauses (Commission Decision (EU) 2021/914), Module 2 (controller to processor), and where relevant the UK International Data Transfer Addendum. [Owner/lawyer: confirm whether the Provider will rely on SCCs or self-certify under the EU-U.S. Data Privacy Framework.]

## 7. Customer's obligations
The Customer is responsible for having a lawful basis for enrolling its learners and for telling them that their progress and results will be shared with the Customer's administrator.

## 8. Return and deletion
On termination, and at the Customer's choice, the Provider will return Customer Data (as a CSV export of progress and certificates) or delete it within [30] days, except certificate verification records (see §1.2) and data the law requires the Provider to keep.

## 9. Liability and order of precedence
Liability under this DPA is subject to the limits in the Agreement. If this DPA conflicts with the Agreement on data protection, this DPA prevails.

Signed for the Customer: ______________________ Date: __________
Signed for the Provider: ______________________ Date: __________

---

## Annex 1: Technical and organisational measures
See `SECURITY_SUMMARY.md`. In short: HTTPS; passwordless one-time sign-in links; HttpOnly/Secure session cookies; per-company access isolation; HMAC-signed certificates; answers never sent to the browser; audit log of administrative actions; hosting-provider disk encryption; daily backups kept [30] days; access to production limited to the Provider's owner.

## Annex 2: Authorised sub-processors [confirm at launch]
| Sub-processor | Purpose | Location |
|---|---|---|
| Railway Corporation | Application and database hosting | United States |
| Cloudflare, Inc. | Website hosting, DNS, network security | Global network; US company |
| [Resend or Postmark] | Transactional email (sign-in links, notices) | United States |
| Stripe, Inc. | Payments (individual purchases only; no learner data for invoiced team seats) | United States |
