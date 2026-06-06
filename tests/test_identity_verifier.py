import unittest
import _bootstrap  # noqa: F401
from contracts import IdentityAssertion, AssuranceLevel
from components.identity_verifier import IdentityVerifier


class TestIdentityVerifier(unittest.TestCase):
    def setUp(self):
        self.v = IdentityVerifier({
            "tok-good": IdentityAssertion("1001", AssuranceLevel.HIGH, True),
        })

    def test_known_session_returns_attestation(self):
        a = self.v.verify("tok-good")
        self.assertTrue(a.verified)
        self.assertEqual(a.subject_id, "1001")
        self.assertEqual(a.assurance, AssuranceLevel.HIGH)

    def test_unknown_session_fails_closed(self):
        a = self.v.verify("tok-unknown")
        self.assertFalse(a.verified)
        self.assertEqual(a.assurance, AssuranceLevel.NONE)

    def test_empty_credential_fails_closed(self):
        self.assertFalse(self.v.verify("").verified)


if __name__ == "__main__":
    unittest.main()
