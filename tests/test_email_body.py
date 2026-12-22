import base64
import unittest

from ghost.skills.email_body import message_text, enrich_email


def part(value, kind="text/plain", filename=""):
    return {
        "mimeType": kind,
        "filename": filename,
        "body": {
            "data": base64.urlsafe_b64encode(
                value.encode()
            ).decode()
        },
    }


class EmailBodyTests(unittest.TestCase):

    def test_plain_preferred_and_attachments_ignored(self):
        self.assertEqual(message_text({"parts": [
            part("HTML alternative", "text/html"),
            part("Position: Engineer"),
            part("Attachment secret", filename="notes.txt"),
        ]}), "Position: Engineer")

    def test_html_visible_only(self):
        text = message_text(part(
            "<p>Position: Engineer</p><script>secret</script>"
            "<blockquote>Old rejection</blockquote>",
            "text/html",
        ))

        self.assertIn("Position: Engineer", text)
        self.assertNotIn("secret", text)
        self.assertNotIn("Old rejection", text)

    def test_body_fields_and_privacy(self):
        result = enrich_email(
            {"subject": "Thank you for applying to Example"},
            "Position: Engineer\nJob ID: 42\nPrivate message",
        )

        self.assertEqual(result["company"], "Example")
        self.assertEqual(result["role"], "Engineer")
        self.assertEqual(result["requisition"], "42")
        self.assertNotIn("Private message", str(result))

    def test_rejection_overrides_confirmation(self):
        result = enrich_email(
            {"subject": "Thank you for applying"},
            "We have decided not to move forward.",
        )

        self.assertEqual(result["category"], "possible_rejection")

    def test_response_subject_extracts_identity(self):
        result = enrich_email(
            {"subject": "Example - In response to your application for Engineer"},
            "We have decided to pursue other candidates.",
        )

        self.assertEqual(result["company"], "Example")
        self.assertEqual(result["role"], "Engineer")
        self.assertEqual(result["suggested_status"], "rejected")

    def test_reply_not_reclassified(self):
        result = enrich_email(
            {"subject": "Fwd: Your application"},
            "We would like to invite you to interview.",
        )

        self.assertEqual(result["category"], "needs_review")

    def test_interview_from_text(self):
        result = enrich_email(
            {"subject": "Application update"},
            "We would like to invite you to an interview.",
        )

        self.assertEqual(result["category"], "possible_interview")

    def test_incomplete_not_counted(self):
        result = enrich_email(
            {"subject": "Application update"},
            "Your application has not been submitted.",
        )

        self.assertEqual(result["category"], "incomplete_application")

    def test_body_confirmation(self):
        result = enrich_email(
            {"subject": "Application update"},
            "We have received your application.",
        )

        self.assertEqual(result["category"], "application_confirmation")

    def test_quoted_text_removed(self):
        text = message_text(part(
            "New update\nOn Monday someone wrote:\nOld rejection"
        ))

        self.assertEqual(text, "New update")
