import unittest
from datetime import datetime, timedelta
import _bootstrap  # noqa: F401
from components import escalation_exit as ex


class TestEscalationExit(unittest.TestCase):
    def test_escalate_record(self):
        r = ex.escalate("gate_denied", {"appointment_id": "A1"})
        self.assertEqual(r.reason, "gate_denied")
        self.assertEqual(r.routed_to, "human_clinic_staff")

    def test_breach_deadline_is_72h(self):
        disc = datetime(2026, 7, 1, 9, 0)
        b = ex.report_breach("unauthorized access", disc)
        self.assertEqual(b.notify_sdaia_by, disc + timedelta(hours=72))
        self.assertTrue(b.notify_subjects)


if __name__ == "__main__":
    unittest.main()
