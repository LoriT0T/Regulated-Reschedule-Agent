"""Shared data contracts (no concern logic — only the shapes units pass).

Importing these is allowed for any component; this is the data layer, not a
sibling component. (COMPARTMENTALIZATION.md: units never import *each other*;
depending on a shared contract is fine.)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum, Enum
from typing import Optional


class AssuranceLevel(IntEnum):
    """Identity assurance, ordered so comparisons are meaningful.

    Mirrors the IAL idea (NIST SP 800-63 / Nafath biometric step-up). The
    required level for an irreversible mutation is HIGH (cat. 5).
    """
    NONE = 0
    BASIC = 1          # self-asserted
    SUBSTANTIAL = 2    # remote proofing
    HIGH = 3           # biometric / Nafath-grade


class Decision(Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"


@dataclass(frozen=True)
class IdentityAssertion:
    """Output of the identity seam: who the system believes the caller is."""
    subject_id: str                 # the verified national/patient id, or ""
    assurance: AssuranceLevel
    verified: bool


@dataclass(frozen=True)
class Appointment:
    appointment_id: str
    patient_id: str
    clinic: str
    appointment_type: str           # key into the clinical-safety ruleset
    start: datetime
    status: str = "booked"          # booked | rescheduled | cancelled


@dataclass(frozen=True)
class Slot:
    clinic: str
    appointment_type: str
    start: datetime
    available: bool = True


@dataclass(frozen=True)
class RescheduleRequest:
    """Structured intent produced by `intake` from untrusted free text."""
    patient_id: str
    appointment_id: str
    requested_start: datetime
    raw_text: str = ""
    channel: str = "chat"


@dataclass
class CheckResult:
    """A single named check feeding the policy gate. Fail-closed by default:
    an absent or errored check is `passed=False`."""
    name: str
    passed: bool = False
    detail: str = ""


@dataclass
class GateOutcome:
    decision: Decision
    reasons: list[str] = field(default_factory=list)
    escalate: bool = False


# The single required assurance level for the irreversible action.
REQUIRED_ASSURANCE_FOR_MUTATION = AssuranceLevel.HIGH
