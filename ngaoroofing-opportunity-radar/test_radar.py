import unittest

from radar import (
    add_manual_signal,
    merge_new_signals,
    parse_cards,
    record_feedback,
    render_report,
    source_host,
)


class RadarTests(unittest.TestCase):
    def setUp(self):
        self.source = {
            "name": "Approved projects page",
            "url": "https://projects.example.ke/notices",
            "allowed_host": "projects.example.ke",
            "topic": "Commercial roofing",
            "selectors": {
                "item": ".notice",
                "title": "h2",
                "link": "a",
                "location": ".location",
                "date": ".date",
            },
        }

    def test_extracts_only_configured_public_fields_on_approved_host(self):
        html = """
        <article class="notice">
          <h2>School roof tender</h2><a href="/tender/42">Details</a>
          <span class="location">Nakuru</span><time class="date">2026-12-01</time>
          <span>Contact person: private data should not be extracted</span>
        </article>
        <article class="notice"><h2>External</h2><a href="https://other.example/test">Details</a></article>
        """
        result = parse_cards(html, self.source, "2026-12-29T00:00:00+00:00")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "School roof tender")
        self.assertEqual(result[0]["url"], "https://projects.example.ke/tender/42")
        self.assertEqual(result[0]["location"], "Nakuru")
        self.assertNotIn("Contact person", str(result[0]))

    def test_rejects_non_https_or_mismatched_host(self):
        self.source["url"] = "http://projects.example.ke/notices"
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            source_host(self.source)

        self.source["url"] = "https://unapproved.example/notices"
        with self.assertRaisesRegex(ValueError, "match allowed_host"):
            source_host(self.source)

    def test_merge_skips_previously_seen_urls(self):
        existing = [{"url": "https://projects.example.ke/tender/42"}]
        discovered = [
            {"url": "https://projects.example.ke/tender/42/"},
            {"url": "https://projects.example.ke/tender/43"},
        ]
        self.assertEqual(merge_new_signals(existing, discovered), 1)
        self.assertEqual(len(existing), 2)

    def test_feedback_drives_separate_content_and_sales_summaries(self):
        signals = []
        post = add_manual_signal(signals, "content", "Roof leak prevention", "Leak prevention")
        opportunity = add_manual_signal(signals, "opportunity", "Warehouse project", "Commercial roofing")
        record_feedback(signals, post["signal_id"], {
            "status": "PUBLISHED",
            "views": 100,
            "likes": 8,
            "comments": 2,
            "qualified_leads": 1,
            "won_sales": 1,
            "revenue_kes": 12000.0,
        })
        record_feedback(signals, opportunity["signal_id"], {"qualified_leads": 1, "quotes": 1, "won_sales": 1, "revenue_kes": 85000.0})

        report = render_report(signals)
        self.assertIn("10.00%", report)
        self.assertIn("Leak prevention", report)
        self.assertIn("12,000.00", report)
        self.assertIn("85,000.00", report)
        self.assertIn("descriptive results, not proof", report)

    def test_feedback_rejects_negative_counts(self):
        signals = []
        signal = add_manual_signal(signals, "content", "Roof maintenance", "Maintenance")
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            record_feedback(signals, signal["signal_id"], {"likes": -1})


if __name__ == "__main__":
    unittest.main()