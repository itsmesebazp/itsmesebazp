#!/usr/bin/env python3
"""Certificate of Completion issuance + verification.

Issues ONLY company completion certificates (the only type the business is authorised
to issue, see 04_AUTHORIZATION). Eligibility gates mirror 14_AUTOMATION_ARCHITECTURE §G.

The HMAC secret must come from a secrets manager in production (env CERT_SIGNING_KEY).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
from dataclasses import dataclass, asdict

ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # no 0/O/1/I ambiguity
REQUIREMENTS = {
    # product: (min final score, artefacts required, live attendance required)
    "P1": (0.75, 3, True),
    "P2": (0.80, 0, False),
    "P3": (0.0, 0, False),   # completion of study plan + 2 simulations; score not a pass standard
}
TITLES = {
    "P1": "AI Governance Practitioner",
    "P2": "AI Literacy for Teams",
    "P3": "AIGP Exam Readiness (independent preparation course)",
}
STATEMENT = ("This Certificate of Completion confirms that the named person completed the course and met "
             "its assessment requirements. It is not a professional certification, licence or accredited "
             "credential, and is not issued or endorsed by any regulator or certification body.")
P3_TRADEMARK = "Not affiliated with or endorsed by the IAPP. AIGP is a trademark of the IAPP."


class IneligibleError(Exception):
    pass


@dataclass
class Certificate:
    cert_id: str
    learner_name: str
    product: str
    course_title: str
    course_version: str
    issued_on: str
    statement: str
    signature: str = ""

    def payload(self) -> bytes:
        d = asdict(self)
        d.pop("signature")
        return json.dumps(d, sort_keys=True, separators=(",", ":")).encode()


def _key() -> bytes:
    k = os.environ.get("CERT_SIGNING_KEY")
    if not k:
        raise RuntimeError("CERT_SIGNING_KEY not set")
    return k.encode()


def new_cert_id(product: str, year: str) -> str:
    return f"GAA-{product}-{year}-" + "".join(secrets.choice(ALPHABET) for _ in range(6))


def check_eligibility(product: str, final_score: float, artefacts_passed: int, attended_live: bool,
                      identity_confirmed: bool, payment_cleared: bool, sme_signoff: bool) -> list[str]:
    if product not in REQUIREMENTS:
        return [f"product {product} is not issued by us (P4 certificates are issued by PECB)"]
    min_score, arts, live = REQUIREMENTS[product]
    problems = []
    if final_score < min_score:
        problems.append(f"final score {final_score:.0%} below {min_score:.0%}")
    if artefacts_passed < arts:
        problems.append(f"{artefacts_passed}/{arts} artefacts passed")
    if live and not attended_live:
        problems.append("live clinic attendance not recorded")
    if not identity_confirmed:
        problems.append("learner identity not confirmed")
    if not payment_cleared:
        problems.append("payment not cleared")
    if product == "P1" and not sme_signoff:
        problems.append("artefact grading sign-off missing")
    return problems


def issue(learner_name: str, product: str, course_version: str, issued_on: str, **gates) -> Certificate:
    problems = check_eligibility(product, **gates)
    if problems:
        raise IneligibleError("; ".join(problems))
    statement = STATEMENT + (" " + P3_TRADEMARK if product == "P3" else "")
    c = Certificate(new_cert_id(product, issued_on[:4]), learner_name, product, TITLES[product],
                    course_version, issued_on, statement)
    c.signature = hmac.new(_key(), c.payload(), hashlib.sha256).hexdigest()
    return c


def verify(cert: Certificate, revoked: set[str] | None = None) -> tuple[bool, str]:
    if revoked and cert.cert_id in revoked:
        return False, "revoked"
    expected = hmac.new(_key(), cert.payload(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, cert.signature):
        return False, "signature mismatch: record altered or not issued by us"
    return True, "valid"


def verification_url(cert_id: str, base: str = "https://verify.example.com/c/") -> str:
    """URL encoded into the certificate's QR code. Replace base with the real domain at launch."""
    return base + cert_id
