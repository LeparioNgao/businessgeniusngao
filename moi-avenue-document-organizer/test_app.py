import re
import tempfile
import unittest
from pathlib import Path

from app import create_app


class OrganizerWebTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.temporary_directory.name)
        self.sample_files = {
            "contract.docx": "Contracts",
            "photo.jpg": "Evidence",
            "filing.pdf": "Filings",
            "email.eml": "Correspondence",
            "unknown.zip": "Other",
        }
        for filename in self.sample_files:
            (self.folder / filename).write_text("synthetic test document", encoding="utf-8")

        app = create_app(self.folder)
        app.config.update(TESTING=True)
        self.client = app.test_client()
        response = self.client.get("/")
        match = re.search(
            rb'<meta name="csrf-token" content="([^"]+)">', response.data
        )
        self.assertIsNotNone(match)
        self.csrf_token = match.group(1).decode("ascii")

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_preview_returns_categories_without_changing_files(self):
        response = self.client.get("/api/preview?folder=/tmp")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["count"], len(self.sample_files))
        self.assertEqual(
            {item["name"]: item["category"] for item in response.json["files"]},
            self.sample_files,
        )
        self.assertTrue(all((self.folder / name).is_file() for name in self.sample_files))
        self.assertFalse((self.folder / "sort_log.txt").exists())

    def test_apply_requires_token_and_explicit_confirmation(self):
        missing_token = self.client.post("/api/apply")
        missing_confirmation = self.client.post(
            "/api/apply", headers={"X-CSRF-Token": self.csrf_token}
        )

        self.assertEqual(missing_token.status_code, 403)
        self.assertEqual(missing_confirmation.status_code, 400)
        self.assertTrue(all((self.folder / name).is_file() for name in self.sample_files))

    def test_apply_moves_and_logs_files_after_confirmation(self):
        response = self.client.post(
            "/api/apply",
            headers={
                "X-CSRF-Token": self.csrf_token,
                "X-Confirm-Apply": "yes",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["count"], len(self.sample_files))
        for filename, category in self.sample_files.items():
            self.assertTrue((self.folder / category / filename).is_file())
        log_lines = (self.folder / "sort_log.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(log_lines), len(self.sample_files))


if __name__ == "__main__":
    unittest.main()