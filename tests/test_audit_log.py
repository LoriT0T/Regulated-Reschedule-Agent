import unittest
import _bootstrap  # noqa: F401
from components.audit_log import AuditLog, AuditEntry


class TestAuditLog(unittest.TestCase):
    def test_append_and_chain_verifies(self):
        log = AuditLog()
        log.append("a", "actor1", {"x": 1})
        log.append("b", "actor1", {"y": 2})
        self.assertEqual(len(log.entries()), 2)
        self.assertTrue(log.verify())

    def test_each_entry_links_to_prev(self):
        log = AuditLog()
        e0 = log.append("a", "x")
        e1 = log.append("b", "x")
        self.assertEqual(e1.prev_hash, e0.entry_hash)

    def test_tamper_is_detected(self):
        log = AuditLog()
        log.append("a", "x", {"amt": 1})
        log.append("b", "x", {"amt": 2})
        # forge the first entry's details, keep its hash -> chain must break
        forged = AuditEntry(0, "a", "x", {"amt": 999},
                            log._entries[0].prev_hash, log._entries[0].entry_hash)
        log._entries[0] = forged
        self.assertFalse(log.verify())


if __name__ == "__main__":
    unittest.main()
