"""CONCERN: decide whether an appointment TYPE may be rescheduled by the agent
autonomously, or must be handed to a human.

This is the seam that keeps the agent ADMINISTRATIVE (SFDA cat. 9): it must never
make a clinical decision. The rule is an ALLOWLIST — only explicitly-safe
administrative appointment types pass; every clinically load-bearing type AND every
unknown type is human-only (FAIL-CLOSED). Adding a type is a deliberate act,
ideally signed off by a licensed clinician (see roadmap).

Owns its rule (COMPARTMENTALIZATION §3.5). Rule changes here, in one place.
"""
from __future__ import annotations

from contracts import CheckResult

# Explicitly safe, purely administrative appointment types the agent MAY move.
SAFE_AUTONOMOUS_TYPES: frozenset[str] = frozenset({
    "primary_care_routine",
    "general_practitioner",
    "dental_checkup",
    "dermatology_routine",
    "nutrition_consult",
    "vaccination_routine",
    "physiotherapy_session",
})

# Known clinically load-bearing types — listed only to give a clear message.
# (Not required for safety: anything not in SAFE_AUTONOMOUS_TYPES is denied anyway.)
KNOWN_HUMAN_ONLY_TYPES: frozenset[str] = frozenset({
    "oncology_chemotherapy",
    "dialysis",
    "pre_operative_assessment",
    "post_operative_followup",
    "antenatal_visit",
    "radiotherapy",
    "transplant_followup",
    "cardiology_intervention",
})


def classify(appointment_type: str) -> CheckResult:
    """Return a CheckResult named 'clinical_safety'. passed=True ONLY for an
    explicitly safe administrative type."""
    t = (appointment_type or "").strip().lower()
    if t in SAFE_AUTONOMOUS_TYPES:
        return CheckResult("clinical_safety", True, f"'{t}' is administratively reschedulable")
    if t in KNOWN_HUMAN_ONLY_TYPES:
        return CheckResult("clinical_safety", False,
                           f"'{t}' is clinically load-bearing — human required")
    return CheckResult("clinical_safety", False,
                       f"'{t}' is unknown type — fail-closed to human")
