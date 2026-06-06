import unittest
import _bootstrap  # noqa: F401
from components import residency_egress_guard as reg


class TestResidency(unittest.TestCase):
    def test_in_kingdom_passes(self):
        self.assertTrue(reg.check_destination("ksa").passed)
        self.assertTrue(reg.check_destination("KSA").passed)

    def test_cross_border_blocked(self):
        self.assertFalse(reg.check_destination("us-east-1").passed)
        self.assertFalse(reg.check_destination("eu").passed)

    def test_unknown_blocked_fails_closed(self):
        self.assertFalse(reg.check_destination("").passed)
        self.assertFalse(reg.check_destination(None).passed)


if __name__ == "__main__":
    unittest.main()
