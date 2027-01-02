"""Certificate of Completion issuance and verification, shared by every program.

We issue ONLY Certificates of Completion (see each program's 04_AUTHORIZATION file). Certificates from
third-party bodies (PECB, IAPP, DPCert and the like) are never issued here.

IDs look like EC-AIG-2027-7KQ2MX: the umbrella brand, the program code, the year and six random characters.
Each certificate is signed with HMAC-SHA256 using CERT_SIGNING_KEY. Keep that key forever: rotating it
makes every earlier certificate fail verification.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
from dataclasses import asdict, dataclass

ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # no 0/O/1/I ambiguity
PREFIX = "EC"
STATEMENT = ("This Certificate of Completion confirms that the named person completed the course and met "
             "its assessment requirements. It is not a professional certification, licence or accredited "
             "credential, and is not issued or endorsed by any regulator or certification body.")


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


def new_cert_id(code: str, year: str) -> str:
    return f"{PREFIX}-{code}-{year}-" + "".join(secrets.choice(ALPHABET) for _ in range(6))


def check_eligibility(*, min_score: float, modules_required: int, final_score: float, modules_passed: int,
                      identity_confirmed: bool, seat_active: bool) -> list[str]:
    """Fully automatic gates. seat_active = the employer assigned a seat (or the individual paid)."""
    problems = []
    if final_score < min_score:
        problems.append(f"final score {final_score:.0%} below {min_score:.0%}")
    if modules_passed < modules_required:
        problems.append(f"{modules_passed}/{modules_required} module quizzes passed")
    if not identity_confirmed:
        problems.append("learner email/sign-in not confirmed")
    if not seat_active:
        problems.append("no active paid or employer-assigned seat")
    return problems


def issue(learner_name: str, *, code: str, title: str, version: str, issued_on: str, min_score: float,
          modules_required: int, extra_statement: str = "", **gates) -> Certificate:
    problems = check_eligibility(min_score=min_score, modules_required=modules_required, **gates)
    if problems:
        raise IneligibleError("; ".join(problems))
    c = Certificate(new_cert_id(code, issued_on[:4]), learner_name, code, title, version, issued_on,
                    (STATEMENT + " " + extra_statement).strip())
    c.signature = hmac.new(_key(), c.payload(), hashlib.sha256).hexdigest()
    return c


def verify(cert: Certificate, revoked: set[str] | None = None) -> tuple[bool, str]:
    if revoked and cert.cert_id in revoked:
        return False, "revoked"
    expected = hmac.new(_key(), cert.payload(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, cert.signature):
        return False, "signature mismatch: record altered or not issued by us"
    return True, "valid"
