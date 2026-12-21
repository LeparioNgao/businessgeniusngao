import os
import unittest
from pathlib import Path
from types import SimpleNamespace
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

    def test_fake_prompt_can_be_answered_without_anthropic(self):
        fake_document_text = (
            "Supplier: Acme Stores Ltd.\n"
            "Payment terms: Payment is due within 30 days.\n"
            "Delivery date: 15 January 2027."
        )
        fake_answer = "Payment is due within 30 days."
        fake_response = SimpleNamespace(
            content=[SimpleNamespace(text=fake_answer)]
        )

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "fake-test-key"}, clear=True):
            with patch("working_with_documents.anthropic.Anthropic") as mock_client_class:
                mock_client = mock_client_class.return_value
                mock_client.messages.create.return_value = fake_response

                answer = documents.answer_question(
                    [fake_document_text],
                    "What are the payment terms?",
                )

        self.assertEqual(answer, fake_answer)
        mock_client.messages.create.assert_called_once()
        call_args = mock_client.messages.create.call_args
        sent_prompt = call_args.kwargs["messages"][0]["content"]
        self.assertIn("What are the payment terms?", sent_prompt)
        self.assertIn(fake_document_text, sent_prompt)
        print("\nFake question: What are the payment terms?")
        print(f"Fake answer: {answer}")


if __name__ == "__main__":
    unittest.main()
