import unittest
import _bootstrap  # noqa: F401
from components import clinical_safety_classifier as csc


class TestClinicalSafety(unittest.TestCase):
    def test_safe_admin_type_passes(self):
        self.assertTrue(csc.classify("primary_care_routine").passed)
        self.assertTrue(csc.classify("DENTAL_CHECKUP").passed)  # case-insensitive

    def test_known_clinical_type_blocked(self):
        self.assertFalse(csc.classify("oncology_chemotherapy").passed)
        self.assertFalse(csc.classify("dialysis").passed)

    def test_unknown_type_fails_closed(self):
        self.assertFalse(csc.classify("some_new_specialty").passed)
        self.assertFalse(csc.classify("").passed)
        self.assertFalse(csc.classify(None).passed)


if __name__ == "__main__":
    unittest.main()
