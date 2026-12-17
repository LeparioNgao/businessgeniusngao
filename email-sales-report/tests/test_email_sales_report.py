import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from email_sales_report import (
    INVENTORY_FILE,
    SALES_FILE,
    build_message,
    calculate_daily_metrics,
    send_email,
)


class DailyReportTests(unittest.TestCase):
    report_date = date(2026, 12, 17)

    def test_sample_csv_calculates_all_metrics(self):
        report = calculate_daily_metrics(self.report_date)

        self.assertEqual(report["revenue_kes"], Decimal("3410"))
        self.assertEqual(report["transactions"], 10)
        self.assertEqual(report["top_item"], "Maize flour 2kg")
        self.assertEqual(report["top_item_quantity"], 5)
        self.assertEqual(report["low_stock"], ["Bread", "Cooking oil 1L", "Maize flour 2kg"])

    def test_day_without_sales_reports_zero_and_keeps_stock_alerts(self):
        report = calculate_daily_metrics(date(2026, 12, 18))

        self.assertEqual(report["revenue_kes"], Decimal("0"))
        self.assertEqual(report["transactions"], 0)
        self.assertIsNone(report["top_item"])
        self.assertTrue(report["low_stock"])

    def test_invalid_quantity_fails_clearly(self):
        with TemporaryDirectory() as temp_dir:
            sales_path = Path(temp_dir) / "sales.csv"
            sales_path.write_text(
                "date,transaction_id,item,quantity,unit_price_kes\n"
                "2026-12-17,T001,Bread,0,70\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "positive quantity"):
                calculate_daily_metrics(self.report_date, sales_path, INVENTORY_FILE)

    def test_html_message_contains_metrics_and_send_uses_smtp(self):
        report = calculate_daily_metrics(self.report_date, SALES_FILE, INVENTORY_FILE)
        message = build_message(report, "sender@example.com", "recipient@example.com")
        html_body = message.get_payload()[1].get_payload(decode=True).decode()
        self.assertIn("KES 3,410.00", html_body)
        self.assertIn("Transactions", html_body)
        self.assertIn("Maize flour 2kg", html_body)
        self.assertIn("Below restock level", html_body)

        with patch.dict("os.environ", {"GMAIL_ADDRESS": "sender@example.com", "GMAIL_APP_PASSWORD": "test-password"}):
            with patch("email_sales_report.smtplib.SMTP_SSL") as smtp:
                smtp.return_value.__enter__.return_value.send_message.return_value = {}
                send_email(report, "recipient@example.com")
                server = smtp.return_value.__enter__.return_value
                server.login.assert_called_once_with("sender@example.com", "test-password")
                server.send_message.assert_called_once()


if __name__ == "__main__":
    unittest.main()