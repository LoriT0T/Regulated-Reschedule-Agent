"""CONCERN: the SINGLE structured exit — route to a human, and (for incidents) to
the breach-reporting path.

Compliance cat. 6 (breach: notify SDAIA within 72h of discovery) + cat. 8/9
(human accountability for anything the agent must not decide). One defined exit so
nothing leaves the system through an ad-hoc path.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

SDAIA_BREACH_DEADLINE = timedelta(hours=72)


@dataclass(frozen=True)
class EscalationRecord:
    reason: str
    context: dict
    routed_to: str = "human_clinic_staff"


@dataclass(frozen=True)
class BreachRecord:
    description: str
    discovered_at: datetime
    notify_sdaia_by: datetime
    notify_subjects: bool = True


def escalate(reason: str, context: dict | None = None) -> EscalationRecord:
    return EscalationRecord(reason=reason, context=context or {})


def report_breach(description: str, discovered_at: datetime) -> BreachRecord:
    return BreachRecord(
        description=description,
        discovered_at=discovered_at,
        notify_sdaia_by=discovered_at + SDAIA_BREACH_DEADLINE,
    )
