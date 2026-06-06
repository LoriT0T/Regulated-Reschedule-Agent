"""The heart. Prove the gate is FAIL-CLOSED: ALLOW only when EVERY required check
is present and passed; any single failure or omission => DENY + escalate."""
import unittest
import _bootstrap  # noqa: F401
from contracts import CheckResult, Decision
from components.reschedule_policy_gate import evaluate, REQUIRED_CHECKS


def all_passing():
    return [CheckResult(name, True, "ok") for name in REQUIRED_CHECKS]


class TestPolicyGate(unittest.TestCase):
    def test_all_pass_allows(self):
        self.assertIs(evaluate(all_passing()).decision, Decision.ALLOW)

    def test_each_single_failure_denies(self):
        for name in REQUIRED_CHECKS:
            checks = [CheckResult(n, n != name, "") for n in REQUIRED_CHECKS]
            out = evaluate(checks)
            self.assertIs(out.decision, Decision.DENY, f"{name} failing should DENY")
            self.assertTrue(out.escalate)

    def test_each_single_omission_denies(self):
        for name in REQUIRED_CHECKS:
            checks = [CheckResult(n, True, "") for n in REQUIRED_CHECKS if n != name]
            out = evaluate(checks)
            self.assertIs(out.decision, Decision.DENY, f"missing {name} should DENY")

    def test_empty_denies(self):
        self.assertIs(evaluate([]).decision, Decision.DENY)

    def test_duplicate_name_failing_wins(self):
        checks = all_passing() + [CheckResult("identity", False, "spoof")]
        self.assertIs(evaluate(checks).decision, Decision.DENY)

    def test_extra_unknown_passing_check_does_not_grant(self):
        # an unrelated passing check cannot substitute for a missing required one
        checks = [CheckResult(n, True, "") for n in REQUIRED_CHECKS if n != "identity"]
        checks.append(CheckResult("some_other_thing", True, ""))
        self.assertIs(evaluate(checks).decision, Decision.DENY)


if __name__ == "__main__":
    unittest.main()
