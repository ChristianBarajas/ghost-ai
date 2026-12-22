import unittest
from unittest.mock import patch

from ghost.skills.local_intelligence import (
    LocalEmailIntelligence,
    grounded_value,
    MAX_CALLS,
)


def email(**overrides):
    return {
        "subject": "Thank you for applying to Anthropic",
        "category": "application_confirmation",
        "company": None,
        "role": None,
        "suggested_status": "applied",
        **overrides,
    }


class LocalIntelligenceTests(unittest.TestCase):

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_missing_fields(self, request):
        request.return_value = {
            "company": "Anthropic",
            "role": "Software Engineer",
            "status": "applied",
        }

        result = LocalEmailIntelligence().enrich(
            email(),
            "We received your Software Engineer application.",
        )

        self.assertEqual(result["company"], "Anthropic")
        self.assertEqual(result["role"], "Software Engineer")

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_status_not_changed(self, request):
        request.return_value = {
            "company": "Anthropic",
            "role": None,
            "status": "rejected",
        }

        result = LocalEmailIntelligence().enrich(email(), "")

        self.assertEqual(result["suggested_status"], "applied")

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_existing_fields_preserved(self, request):
        request.return_value = {
            "company": "Google",
            "role": "Engineer",
            "status": "applied",
        }

        result = LocalEmailIntelligence().enrich(
            email(company="Anthropic"),
            "Google Engineer",
        )

        self.assertEqual(result["company"], "Anthropic")

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_job_recommendation(self, request):
        original = email(
            category="job_recommendation",
            suggested_status=None,
        )

        result = LocalEmailIntelligence().enrich(original, "")

        self.assertEqual(result, original)
        request.assert_not_called()

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_forwarded_email(self, request):
        original = email(
            subject="Fwd: Thank you for applying",
        )

        result = LocalEmailIntelligence().enrich(original, "")

        self.assertEqual(result, original)
        request.assert_not_called()

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_complete_record(self, request):
        original = email(
            company="Anthropic",
            role="Software Engineer",
        )

        result = LocalEmailIntelligence().enrich(original, "")

        self.assertEqual(result, original)
        request.assert_not_called()

    def test_hallucinated_value(self):
        self.assertIsNone(
            grounded_value(
                "Google",
                "Thank you for applying to Anthropic",
            )
        )

    def test_unknown_value(self):
        self.assertIsNone(
            grounded_value("Unknown", "Unknown role")
        )

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_offline_fallback(self, request):
        request.side_effect = OSError("Offline")

        engine = LocalEmailIntelligence()
        original = email()

        self.assertEqual(
            engine.enrich(original, ""),
            original,
        )

        self.assertEqual(
            engine.enrich(original, ""),
            original,
        )

        self.assertFalse(engine.available)
        self.assertEqual(request.call_count, 1)

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_call_limit(self, request):
        engine = LocalEmailIntelligence()
        engine.calls = MAX_CALLS

        engine.enrich(email(), "")

        request.assert_not_called()

    @patch("ghost.skills.local_intelligence.request_extraction")
    def test_original_not_modified(self, request):
        request.return_value = {
            "company": "Anthropic",
            "role": None,
            "status": "applied",
        }

        original = email()
        LocalEmailIntelligence().enrich(original, "")

        self.assertIsNone(original["company"])


if __name__ == "__main__":
    unittest.main()
