import unittest

from ghost.skills.email_intelligence import classify_email


class EmailIntelligenceTests(unittest.TestCase):

    def classify(self, subject, sender=""):
        return classify_email({
            "subject": subject,
            "sender": sender,
            "date": "Sat, 19 Dec 2026 12:00:00 +0000",
        })

    def test_application_confirmation(self):
        result = self.classify(
            "Your application to Software Engineer at Example Company"
        )
        self.assertEqual(
            result["category"], "application_confirmation"
        )
        self.assertEqual(result["company"], "Example Company")
        self.assertEqual(result["role"], "Software Engineer")

    def test_generic_confirmation(self):
        result = self.classify("Thank you for applying!")
        self.assertEqual(
            result["category"], "application_confirmation"
        )
        self.assertIsNone(result["company"])
        self.assertIsNone(result["role"])

    def test_job_recommendation(self):
        result = self.classify(
            "Apply now to Software Engineer at Example Company"
        )
        self.assertEqual(result["category"], "job_recommendation")
        self.assertIsNone(result["suggested_status"])

    def test_incomplete_application(self):
        result = self.classify("Your job application is incomplete!")
        self.assertEqual(
            result["category"], "incomplete_application"
        )
        self.assertIsNone(result["suggested_status"])

    def test_interview(self):
        result = self.classify("Interview invitation")
        self.assertEqual(result["category"], "possible_interview")

    def test_rejection(self):
        result = self.classify("Not moving forward with your application")
        self.assertEqual(result["category"], "possible_rejection")

    def test_ambiguous_update(self):
        result = self.classify("Example Company - Application Update")
        self.assertEqual(result["category"], "needs_review")

    def test_forwarded_message(self):
        result = self.classify(
            "Fwd: Your application to Engineer at Example Company"
        )
        self.assertEqual(result["category"], "needs_review")

    def test_email_date(self):
        result = self.classify("Application received")
        self.assertEqual(result["email_date"], "2026-12-19")

    def test_original_email_not_modified(self):
        email = {"subject": "Thank you for applying"}
        original = dict(email)
        classify_email(email)
        self.assertEqual(email, original)


if __name__ == "__main__":
    unittest.main()
