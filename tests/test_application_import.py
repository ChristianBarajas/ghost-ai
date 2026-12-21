import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ghost.skills.application_import import import_application
from ghost.skills.job_applications import list_applications, track_application


class ApplicationImportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)

        database = patch(
            "ghost.memory.database.DB_PATH",
            Path(directory.name) / "test.db",
        )

        database.start()
        self.addCleanup(database.stop)

    def test_import(self):
        result = import_application("Example", "Engineer", "2026-01-01")
        self.assertTrue(result["created"])
        self.assertEqual(len(list_applications()), 1)

    def test_duplicate(self):
        import_application("Example", "Software Engineer", "2026-01-01")
        result = import_application(" example ", "SOFTWARE  ENGINEER", "2026-01-02")
        self.assertFalse(result["created"])
        self.assertEqual(len(list_applications()), 1)

    def test_existing_status(self):
        track_application("Example", "Engineer", status="interview",
                          applied_at="2026-01-01")
        result = import_application("Example", "Engineer", "2026-01-02")
        self.assertFalse(result["created"])
        self.assertEqual(result["application"]["status"], "interview")

    def test_blank_company(self):
        with self.assertRaises(ValueError):
            import_application(" ", "Engineer", "2026-01-01")

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            import_application("Example", "Engineer", "invalid")

    def test_future_date(self):
        with self.assertRaises(ValueError):
            import_application("Example", "Engineer", "2999-01-01")

    def test_different_roles(self):
        import_application("Example", "Backend", "2026-01-01")
        import_application("Example", "Frontend", "2026-01-01")
        self.assertEqual(len(list_applications()), 2)
