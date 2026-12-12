import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app import app


class ComplaintReplyTest(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_home_page_has_one_textbox_and_one_button(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Customer's complaint", response.data)
        self.assertIn(b"Generate Reply", response.data)

    def test_three_complaint_types_generate_drafts(self):
        complaints = [
            "My delivery was promised yesterday and still has not arrived.",
            "The blender I bought arrived with a cracked jar.",
            "The room was not ready when we arrived for check-in.",
        ]
        expected_replies = [
            "I'm sorry your delivery is late. Please share your order number so we can check its status.",
            "I'm sorry the blender arrived damaged. Please send your order number and a photo so we can review the issue.",
            "I'm sorry the room was not ready at check-in. Please share your booking name so we can look into what happened.",
        ]
        mock_responses = [
            SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=reply))])
            for reply in expected_replies
        ]

        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}, clear=True):
            with patch("app.OpenAI") as mock_openai:
                mock_openai.return_value.chat.completions.create.side_effect = mock_responses
                for complaint, expected in zip(complaints, expected_replies):
                    with self.subTest(complaint=complaint):
                        response = self.client.post("/api/reply", json={"complaint": complaint})
                        self.assertEqual(response.status_code, 200)
                        self.assertEqual(response.get_json(), {"reply": expected})

        self.assertEqual(mock_openai.return_value.chat.completions.create.call_count, 3)

    def test_missing_api_key_returns_setup_error(self):
        with patch.dict(os.environ, {}, clear=True):
            with patch("app.OpenAI") as mock_openai:
                response = self.client.post("/api/reply", json={"complaint": "My order is late."})

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json(), {"error": "The AI service is not configured yet."})
        mock_openai.assert_not_called()

    def test_empty_complaint_is_rejected(self):
        response = self.client.post("/api/reply", json={"complaint": "   "})
        self.assertEqual(response.status_code, 400)

    def test_oversized_complaint_is_rejected(self):
        response = self.client.post("/api/reply", json={"complaint": "x" * 5001})
        self.assertEqual(response.status_code, 400)

    def test_provider_failure_does_not_expose_details(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}, clear=True):
            with patch("app.OpenAI") as mock_openai:
                mock_openai.return_value.chat.completions.create.side_effect = RuntimeError("private provider detail")
                with self.assertLogs("app", level="ERROR") as captured_logs:
                    response = self.client.post("/api/reply", json={"complaint": "My order is late."})

        self.assertEqual(response.status_code, 502)
        self.assertNotIn("private provider detail", response.get_data(as_text=True))
        self.assertIn("RuntimeError", " ".join(captured_logs.output))
        self.assertNotIn("private provider detail", " ".join(captured_logs.output))


if __name__ == "__main__":
    unittest.main()