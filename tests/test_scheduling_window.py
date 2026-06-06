import unittest
from datetime import datetime, timedelta
import _bootstrap  # noqa: F401
from components import scheduling_window as sw

NOW = datetime(2026, 7, 1, 9, 0)


class TestSchedulingWindow(unittest.TestCase):
    def test_valid_future_slot_passes(self):
        current = NOW + timedelta(days=3)
        requested = NOW + timedelta(days=10)
        self.assertTrue(sw.check(NOW, current, requested).passed)

    def test_too_soon_fails(self):
        requested = NOW + timedelta(minutes=30)  # < MIN_LEAD (2h)
        self.assertFalse(sw.check(NOW, NOW + timedelta(days=3), requested).passed)

    def test_beyond_horizon_fails(self):
        requested = NOW + timedelta(days=400)
        self.assertFalse(sw.check(NOW, NOW + timedelta(days=3), requested).passed)

    def test_current_too_imminent_fails(self):
        current = NOW + timedelta(minutes=30)  # < CURRENT_CUTOFF (1h)
        requested = NOW + timedelta(days=5)
        self.assertFalse(sw.check(NOW, current, requested).passed)


if __name__ == "__main__":
    unittest.main()
