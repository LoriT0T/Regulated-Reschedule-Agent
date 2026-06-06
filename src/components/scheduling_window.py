"""CONCERN: the temporal rules for a valid reschedule.

A reschedule is only permitted if (a) the NEW slot is far enough in the future
(min lead time), (b) it is not beyond the booking horizon, and (c) the CURRENT
appointment is not so imminent that a self-service move is unsafe (cutoff).
Pure deterministic math (RELIABILITY §1). Owns its thresholds in one place.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from contracts import CheckResult

MIN_LEAD = timedelta(hours=2)        # new slot must be >= now + 2h
MAX_HORIZON = timedelta(days=365)    # and <= now + 1 year
CURRENT_CUTOFF = timedelta(hours=1)  # cannot self-move if current appt < 1h away


def check(now: datetime, current_start: datetime, requested_start: datetime) -> CheckResult:
    name = "scheduling_window"
    if requested_start < now + MIN_LEAD:
        return CheckResult(name, False, "new slot too soon (< min lead time)")
    if requested_start > now + MAX_HORIZON:
        return CheckResult(name, False, "new slot beyond booking horizon")
    if current_start - now < CURRENT_CUTOFF:
        return CheckResult(name, False, "current appointment too imminent — human required")
    return CheckResult(name, True, "within scheduling window")
