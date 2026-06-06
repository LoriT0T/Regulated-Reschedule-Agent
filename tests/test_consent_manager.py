import unittest
import _bootstrap  # noqa: F401
from components.consent_manager import ConsentManager


class TestConsent(unittest.TestCase):
    def test_no_consent_fails_closed(self):
        self.assertFalse(ConsentManager().has_consent("1001", "reschedule").passed)

    def test_consent_is_per_purpose(self):
        c = ConsentManager()
        c.grant("1001", "reschedule")
        self.assertTrue(c.has_consent("1001", "reschedule").passed)
        # consent for one purpose does not leak to another
        self.assertFalse(c.has_consent("1001", "marketing").passed)

    def test_retention_overrides_deletion(self):
        c = ConsentManager()
        self.assertFalse(c.may_delete(under_retention_duty=True))
        self.assertTrue(c.may_delete(under_retention_duty=False))


if __name__ == "__main__":
    unittest.main()
