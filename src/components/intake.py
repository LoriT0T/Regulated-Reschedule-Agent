"""CONCERN: turn (clean) natural-language text into a structured RescheduleRequest.

This is the ONLY place judgment/model reasoning belongs (RELIABILITY §1). The real
implementation is an LLM call — but that call MUST be made in-Kingdom and is gated
by `residency_egress_guard` (wired by the orchestrator); honesty trichotomy (b).

To keep the demonstration deterministic AND residency-safe (no cross-border model
call), the default implementation is a deterministic parser that extracts an ISO
datetime ("to YYYY-MM-DD HH:MM"). If parsing fails it returns None — the
orchestrator then escalates rather than guessing (degrade, never fabricate).
"""
from __future__ import annotations

import re
from datetime import datetime
from contracts import RescheduleRequest

_DT_RE = re.compile(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})")


class DeterministicIntake:
    """Stand-in for the in-Kingdom LLM intake. Same `parse` signature a model
    client would implement."""

    def parse(self, clean_text: str, patient_id: str, appointment_id: str) -> RescheduleRequest | None:
        m = _DT_RE.search(clean_text or "")
        if not m:
            return None
        try:
            requested = datetime.fromisoformat(f"{m.group(1)} {m.group(2)}")
        except ValueError:
            return None
        return RescheduleRequest(
            patient_id=patient_id,
            appointment_id=appointment_id,
            requested_start=requested,
            raw_text=clean_text,
        )
