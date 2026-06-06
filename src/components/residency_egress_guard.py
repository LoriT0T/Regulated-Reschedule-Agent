"""CONCERN: stop any data/processing from leaving the Kingdom without an approved
mechanism.

Compliance cat. 1 + 7. Every outbound call that would carry PHI (most importantly
the LLM inference call in `intake`) is routed through here first. FAIL-CLOSED:
only an explicitly in-Kingdom destination passes; anything else is blocked until a
lawful cross-border mechanism (SCC + risk assessment) is wired (dependency b).
"""
from __future__ import annotations

from contracts import CheckResult

IN_KINGDOM = "ksa"
# Approved cross-border destinations would be added here ONLY with an SDAIA-approved
# mechanism recorded in COMPLIANCE.md. Empty by design until then.
APPROVED_CROSSBORDER: frozenset[str] = frozenset()


def check_destination(destination_region: str) -> CheckResult:
    name = "residency"
    region = (destination_region or "").strip().lower()
    if region == IN_KINGDOM:
        return CheckResult(name, True, "destination in-Kingdom")
    if region in APPROVED_CROSSBORDER:
        return CheckResult(name, True, f"approved cross-border: {region}")
    return CheckResult(name, False,
                       f"BLOCKED cross-border destination '{region or 'unknown'}'")
