import json
import tempfile
import unittest
from pathlib import Path

from file_automation import organize_folder


SAMPLE_FILES = {
    "contract.docx": "Contracts",
    "old-contract.doc": "Contracts",
    "photo.jpg": "Evidence",
    "photo.jpeg": "Evidence",
    "scan.png": "Evidence",
    "filing.pdf": "Filings",
    "email.txt": "Correspondence",
    "message.eml": "Correspondence",
    "archive.zip": "Other",
    "notes.PDF": "Filings",
    "unknown.bin": "Other",
}


class FileAutomationTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.temporary_directory.name)
        for filename in SAMPLE_FILES:
            (self.folder / filename).write_text("synthetic test document", encoding="utf-8")

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_dry_run_does_not_change_filesystem(self):
        actions = organize_folder(self.folder)

        self.assertEqual(len(actions), len(SAMPLE_FILES))
        self.assertTrue(all((self.folder / name).is_file() for name in SAMPLE_FILES))
        self.assertFalse((self.folder / "sort_log.txt").exists())
        self.assertFalse(any((self.folder / category).exists() for category in set(SAMPLE_FILES.values())))

    def test_apply_sorts_without_overwriting_and_logs_each_move(self):
        contracts_folder = self.folder / "Contracts"
        contracts_folder.mkdir()
        (contracts_folder / "contract.docx").write_text("existing file", encoding="utf-8")

        actions = organize_folder(self.folder, dry_run=False)
        log_path = self.folder / "sort_log.txt"
        records = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]

        self.assertEqual(len(actions), len(SAMPLE_FILES))
        self.assertEqual(len(records), len(SAMPLE_FILES))
        self.assertEqual((contracts_folder / "contract.docx").read_text(encoding="utf-8"), "existing file")
        self.assertTrue((contracts_folder / "contract_1.docx").is_file())
        for filename, category in SAMPLE_FILES.items():
            if filename == "contract.docx":
                continue
            self.assertTrue((self.folder / category / filename).is_file())
        for record in records:
            self.assertTrue(record["timestamp"])
            self.assertTrue(Path(record["original_path"]).is_absolute())
            self.assertTrue(Path(record["destination_path"]).is_absolute())

        self.assertEqual(organize_folder(self.folder, dry_run=False), [])
        self.assertEqual(len(log_path.read_text(encoding="utf-8").splitlines()), len(SAMPLE_FILES))

    def test_missing_folder_is_rejected(self):
        with self.assertRaises(ValueError):
            organize_folder(self.folder / "missing")


if __name__ == "__main__":
    unittest.main()