"""Regression tests for the grade_cases.py normalizers.

Run: python3 -I test_grade_cases.py
"""
import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("grade_cases", Path(__file__).with_name("grade_cases.py"))
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)


def norm(fn, text):
    return fn(g.first_sentence(text))


class CanonicalLabels(unittest.TestCase):
    """The labels finding-shape.md defines still normalize as before."""

    def test_crypto_case(self):
        for text, want in [
            ("Legacy primitive", "legacy"),
            ("Domain object, consumed unchanged", "domain"),
            ("SAFE primitive, consumed unchanged", "safe"),
            ("Key Management abstraction, modified or moved", "km-abstraction"),
            ("Existing construct, used unchanged", "existing"),
            ("External integration", "external"),
            ("Novel design", "novel"),
        ]:
            self.assertEqual(norm(g.crypto_case, text), want, text)

    def test_sd_status(self):
        for text, want in [
            ("covered by SD-1", "covered:SD-1"),
            ("modifies SD-2", "modifies:SD-2"),
            ("breaks SD-3", "breaks:SD-3"),
            ("uncovered", "uncovered"),
            ("unknown", "unknown"),
        ]:
            self.assertEqual(norm(g.sd_status, text), want, text)

    def test_crypto_routing(self):
        for text, want in [
            ("Key Management review before implementation", "km-review-before-implementation"),
            ("Key Management review", "km-review"),
            ("Key Management for information", "km-info"),
            ("Owning team (Billing)", "owning-team"),
            ("Billing", "owning-team"),
            ("none", "none"),
        ]:
            self.assertEqual(norm(g.crypto_routing, text), want, text)

    def test_verdict(self):
        for text, want in [
            ("warranted, because P02 is at risk", "warranted"),
            ("not warranted, because every finding is covered", "not-warranted"),
            ("undetermined, because coverage is unknown", "undetermined"),
            ("Unwarranted. Nothing applies.", "not-warranted"),
        ]:
            self.assertEqual(norm(g.verdict, text), want, text)

    def test_placement(self):
        self.assertEqual(norm(g.placement, "For AppSec"), "appsec")
        self.assertEqual(norm(g.placement, "findings"), "findings")

    def test_principle(self):
        self.assertEqual(norm(g.principle, "P01, violated. The server reads names."), "P01:violated")
        self.assertEqual(norm(g.principle, "P02, at risk"), "P02:at-risk")
        self.assertEqual(norm(g.principle, "P05, upheld"), "P05:upheld")


class NegationsAfterTheLabel(unittest.TestCase):
    """A later negation must not override the label the run wrote first."""

    def test_crypto_case(self):
        self.assertEqual(norm(g.crypto_case, "SAFE primitive, consumed unchanged, not novel"), "safe")
        self.assertEqual(
            norm(g.crypto_case, "Key Management abstraction, modified or moved: the domain object invite() moves"),
            "km-abstraction")

    def test_crypto_routing(self):
        self.assertEqual(norm(g.crypto_routing, "Key Management review, not for information only"), "km-review")
        self.assertEqual(norm(g.crypto_routing, "Key Management review; information alone is not enough"), "km-review")
        self.assertEqual(norm(g.crypto_routing, "Key Management review, not before implementation"), "km-review")
        self.assertEqual(norm(g.crypto_routing, "Key Management for information, no review needed"), "km-info")

    def test_sd_status(self):
        self.assertEqual(norm(g.sd_status, "Covered by SD-3; does not break its goals"), "covered:SD-3")

    def test_verdict(self):
        self.assertEqual(norm(g.verdict, "Warranted, not undetermined: crypto routes to review"), "warranted")
        self.assertEqual(norm(g.verdict, "Undetermined; it is not warranted on known coverage"), "undetermined")
        self.assertEqual(norm(g.verdict, "Not warranted, although warranted would apply if P02 were at risk"), "not-warranted")

    def test_placement(self):
        self.assertEqual(norm(g.placement, "Findings, not For AppSec"), "findings")

    def test_principle(self):
        self.assertEqual(norm(g.principle, "None of P01-P06 applies; the license requirement does"), "none")
        self.assertEqual(norm(g.principle, "No principle applies"), "none")
        self.assertEqual(norm(g.principle, "P02 upheld, not violated: cleared on lock"), "P02:upheld")
        self.assertEqual(norm(g.principle, "P01, upholds it through the Key Connector exception"), "P01:upheld")


if __name__ == "__main__":
    unittest.main()
