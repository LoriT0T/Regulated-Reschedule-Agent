import unittest
from datetime import datetime
import _bootstrap  # noqa: F401
from components.intake import DeterministicIntake


class TestIntake(unittest.TestCase):
    def setUp(self):
        self.intake = DeterministicIntake()

    def test_parses_datetime(self):
        req = self.intake.parse("move to 2026-07-08 09:00 please", "1001", "A1")
        self.assertIsNotNone(req)
        self.assertEqual(req.requested_start, datetime(2026, 7, 8, 9, 0))
        self.assertEqual(req.patient_id, "1001")

    def test_unparseable_returns_none(self):
        self.assertIsNone(self.intake.parse("sometime next week maybe", "1001", "A1"))

    def test_empty_returns_none(self):
        self.assertIsNone(self.intake.parse("", "1001", "A1"))


if __name__ == "__main__":
    unittest.main()
