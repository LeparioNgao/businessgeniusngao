import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from daily_writing_lessons import (
    build_message,
    choose_lesson,
    deliver_lesson,
    read_state,
    save_state,
)


def lesson(url, title="A Writing Lesson"):
    return {
        "source": "Example Source",
        "title": title,
        "url": url,
        "published": "Thu, 18 Dec 2026 10:00:00 +0000",
        "published_timestamp": 1,
    }


class WritingLessonTests(unittest.TestCase):
    def test_selects_unseen_and_cycles_after_all_sources_are_used(self):
        lessons = [lesson("https://example.com/new"), lesson("https://example.com/old")]
        selected, state = choose_lesson(lessons, ["https://example.com/new"])
        self.assertEqual(selected["url"], "https://example.com/old")
        self.assertEqual(state, ["https://example.com/new", "https://example.com/old"])

        selected, state = choose_lesson(lessons, state)
        self.assertEqual(selected["url"], "https://example.com/new")
        self.assertEqual(state, ["https://example.com/new"])

    def test_message_links_source_and_does_not_copy_article_body(self):
        item = lesson("https://example.com/lesson?x=1&y=2", "Clear <strong>Writing</strong>")
        message = build_message(item, "reader@example.com", "sender@example.com")
        html_body = message.get_payload()[1].get_payload(decode=True).decode()
        self.assertIn("Clear &lt;strong&gt;Writing&lt;/strong&gt;", html_body)
        self.assertIn("https://example.com/lesson?x=1&amp;y=2", html_body)
        self.assertIn("10-minute practice", html_body)
        self.assertNotIn("content:encoded", html_body)

    def test_delivery_records_link_only_after_send_succeeds(self):
        item = lesson("https://example.com/lesson")
        with TemporaryDirectory() as directory:
            state_path = Path(directory) / "sent.json"
            with patch("daily_writing_lessons.send_lesson") as send, \
                    patch("daily_writing_lessons.logging.info") as log:
                result = deliver_lesson([item], state_path, "reader@example.com")
            self.assertEqual(result, item)
            send.assert_called_once_with(item, "reader@example.com")
            self.assertEqual(read_state(state_path), [item["url"]])
            log.assert_called_once_with(
                "status=success feed_entries_processed=%d source=%s url=%s",
                1, item["source"], item["url"])

    def test_send_failure_does_not_mark_lesson_as_sent(self):
        item = lesson("https://example.com/lesson")
        with TemporaryDirectory() as directory:
            state_path = Path(directory) / "sent.json"
            with patch("daily_writing_lessons.send_lesson", side_effect=OSError("SMTP down")):
                with patch("daily_writing_lessons.logging.error") as log:
                    with self.assertRaisesRegex(OSError, "SMTP down"):
                        deliver_lesson([item], state_path, "reader@example.com")
                    log.assert_called_once()
                    self.assertEqual(log.call_args.args[:2],
                                     ("status=error feed_entries_processed=%d error=%s", 1))
                    self.assertEqual(str(log.call_args.args[2]), "SMTP down")
            self.assertEqual(read_state(state_path), [])

    def test_state_write_and_read(self):
        with TemporaryDirectory() as directory:
            state_path = Path(directory) / "sent.json"
            save_state(["https://example.com/lesson"], state_path)
            self.assertEqual(read_state(state_path), ["https://example.com/lesson"])


if __name__ == "__main__":
    unittest.main()