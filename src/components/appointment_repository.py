"""CONCERN: the appointment SYSTEM OF RECORD — read appointments, check slot
availability, and commit the (only) irreversible mutation.

Compliance cat. 1 (residency: region-pinned) + cat. 4 (every op is reportable to
the audit seam by the orchestrator). Honesty trichotomy (b): the real far-end is
MAWID / SEHHATY (MOH) or a hospital HIS — NOT NPHIES (that is claims/insurance).
This in-memory store is MAWID-SHAPED so the interface matches.

The mutation is IDEMPOTENT (RELIABILITY §3): committing the same reschedule twice
yields the same end state, never a double move.
"""
from __future__ import annotations

from datetime import datetime
from contracts import Appointment, Slot


class SlotUnavailable(Exception):
    pass


class AppointmentNotFound(Exception):
    pass


class AppointmentRepository:
    REGION = "ksa"  # residency: this store lives in-Kingdom by construction

    def __init__(self, appointments: list[Appointment] | None = None,
                 slots: list[Slot] | None = None):
        self._appts: dict[str, Appointment] = {a.appointment_id: a for a in (appointments or [])}
        self._slots: list[Slot] = list(slots or [])

    # --- reads ---
    def get_appointment(self, appointment_id: str) -> Appointment:
        a = self._appts.get(appointment_id)
        if a is None:
            raise AppointmentNotFound(appointment_id)
        return a

    def slot_available(self, clinic: str, appointment_type: str, start: datetime) -> bool:
        return any(
            s.available and s.clinic == clinic
            and s.appointment_type == appointment_type and s.start == start
            for s in self._slots
        )

    # --- the one mutation ---
    def commit_reschedule(self, appointment_id: str, new_start: datetime) -> Appointment:
        """Move an appointment to new_start. Idempotent. Raises if the appointment
        is gone or the target slot is not available for that clinic+type."""
        appt = self.get_appointment(appointment_id)
        if appt.start == new_start and appt.status == "rescheduled":
            return appt  # idempotent no-op
        if not self.slot_available(appt.clinic, appt.appointment_type, new_start):
            raise SlotUnavailable(f"{appt.clinic}/{appt.appointment_type}@{new_start}")
        # free is consumed; old slot reopened
        self._consume_slot(appt.clinic, appt.appointment_type, new_start)
        self._reopen_slot(appt.clinic, appt.appointment_type, appt.start)
        moved = Appointment(appt.appointment_id, appt.patient_id, appt.clinic,
                            appt.appointment_type, new_start, status="rescheduled")
        self._appts[appointment_id] = moved
        return moved

    def _consume_slot(self, clinic, atype, start):
        self._slots = [
            Slot(s.clinic, s.appointment_type, s.start,
                 available=False if (s.clinic == clinic and s.appointment_type == atype and s.start == start)
                 else s.available)
            for s in self._slots
        ]

    def _reopen_slot(self, clinic, atype, start):
        self._slots.append(Slot(clinic, atype, start, available=True))
