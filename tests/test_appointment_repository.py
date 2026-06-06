import unittest
from datetime import datetime
import _bootstrap  # noqa: F401
from contracts import Appointment, Slot
from components.appointment_repository import (
    AppointmentRepository, SlotUnavailable, AppointmentNotFound,
)

T1 = datetime(2026, 7, 1, 9, 0)
T2 = datetime(2026, 7, 8, 9, 0)


def repo():
    return AppointmentRepository(
        appointments=[Appointment("A1", "1001", "phc_riyadh", "primary_care_routine", T1)],
        slots=[Slot("phc_riyadh", "primary_care_routine", T2, True)],
    )


class TestRepository(unittest.TestCase):
    def test_get_missing_raises(self):
        with self.assertRaises(AppointmentNotFound):
            repo().get_appointment("nope")

    def test_commit_moves_to_available_slot(self):
        r = repo()
        moved = r.commit_reschedule("A1", T2)
        self.assertEqual(moved.start, T2)
        self.assertEqual(moved.status, "rescheduled")

    def test_commit_to_unavailable_slot_raises(self):
        r = repo()
        with self.assertRaises(SlotUnavailable):
            r.commit_reschedule("A1", datetime(2026, 7, 9, 9, 0))

    def test_commit_is_idempotent(self):
        r = repo()
        first = r.commit_reschedule("A1", T2)
        again = r.commit_reschedule("A1", T2)  # repeats must not double-move/raise
        self.assertEqual(first.start, again.start)


if __name__ == "__main__":
    unittest.main()
