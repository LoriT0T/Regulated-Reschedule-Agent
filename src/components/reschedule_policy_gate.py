"""CONCERN: THE gate. Decide whether the one irreversible action (mutating an
appointment) is permitted. FAIL-CLOSED.

This is the safety heart (RED_LINES irreversibility gate). It owns the combination
rule: ALLOW iff EVERY required check is present AND passed. A missing required
check, a failed check, or any unexpected error => DENY + escalate. The gate makes
NO external calls and reaches into NO sibling — the orchestrator gathers each
CheckResult and hands them here. That isolation is what makes the rule auditable.
"""
from __future__ import annotations

from contracts import CheckResult, GateOutcome, Decision

# The complete set of conditions that MUST all hold for a reschedule.
REQUIRED_CHECKS: frozenset[str] = frozenset({
    "identity",            # caller verified to required assurance
    "ownership",           # verified subject owns THIS appointment
    "clinical_safety",     # appointment type is administratively reschedulable
    "slot_valid",          # target slot exists & is free in the system of record
    "scheduling_window",   # within temporal policy
    "consent",             # explicit lawful basis for purpose 'reschedule'
    "residency",           # no unlawful cross-border data flow occurred
    "input_guardrail",     # the originating text was not malicious
})


def evaluate(checks: list[CheckResult]) -> GateOutcome:
    by_name: dict[str, CheckResult] = {}
    for c in checks:
        # If two results share a name, the failing one wins (fail-closed).
        if c.name not in by_name or not c.passed:
            by_name[c.name] = c

    reasons: list[str] = []

    missing = REQUIRED_CHECKS - set(by_name)
    for m in sorted(missing):
        reasons.append(f"missing required check: {m}")

    for name in sorted(REQUIRED_CHECKS & set(by_name)):
        c = by_name[name]
        if not c.passed:
            reasons.append(f"failed: {name} ({c.detail})")

    if reasons:
        return GateOutcome(Decision.DENY, reasons, escalate=True)
    return GateOutcome(Decision.ALLOW, ["all required checks passed"], escalate=False)
