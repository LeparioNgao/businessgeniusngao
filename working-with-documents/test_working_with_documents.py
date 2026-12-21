import os
import unittest
from pathlib import Path
from unittest.mock import patch

import working_with_documents as documents


class WorkingWithDocumentsTests(unittest.TestCase):
    def test_split_text_returns_chunks_within_size(self):
        text = "\n\n".join(["A" * 500, "B" * 500, "C" * 500])

        chunks = documents.split_text(text, chunk_size=700)

        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk) <= 700 for chunk in chunks))

    def test_missing_pdf_is_reported(self):
        missing = Path("does-not-exist.pdf")

        with self.assertRaises(FileNotFoundError):
            documents.extract_pdf_text(missing)

    def test_relevance_prefers_matching_chunk(self):
        chunks = [
            "The office opens on Monday.",
            "Payment is due within 30 days.",
            "The delivery location is Nairobi.",
        ]

        selected = documents.select_relevant_chunks(chunks, "What are the payment terms?")

        self.assertIn("Payment is due within 30 days.", selected)

    def test_answer_question_requires_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "ANTHROPIC_API_KEY"):
                documents.answer_question(["Contract text"], "What is the deadline?")


if __name__ == "__main__":
    unittest.main()
