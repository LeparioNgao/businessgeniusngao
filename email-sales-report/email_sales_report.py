import argparse
import csv
import logging
import os
import smtplib
import time
from collections import Counter
from datetime import date
from decimal import Decimal
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from html import escape
from pathlib import Path

import schedule
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent
SALES_FILE = PROJECT_DIR / "sales_records.csv"
INVENTORY_FILE = PROJECT_DIR / "inventory.csv"
load_dotenv(PROJECT_DIR / ".env")
logging.basicConfig(
    filename=PROJECT_DIR / "email_log.txt",
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
)


def calculate_daily_metrics(report_date=None, sales_path=None, inventory_path=None):
    report_date = report_date or date.today()
    sales_path = sales_path or SALES_FILE
    inventory_path = inventory_path or INVENTORY_FILE
    quantities = Counter()
    transaction_ids = set()
    revenue = Decimal("0")

    with sales_path.open(newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            if row["date"] != report_date.isoformat():
                continue
            item = row["item"].strip()
            transaction_id = row["transaction_id"].strip()
            quantity = int(row["quantity"])
            price = Decimal(row["unit_price_kes"])
            if not item or not transaction_id or quantity <= 0 or price < 0:
                raise ValueError("Sales rows need an item, transaction ID, positive quantity, and non-negative price.")
            quantities[item] += quantity
            transaction_ids.add(transaction_id)
            revenue += quantity * price

    low_stock = []
    with inventory_path.open(newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            if int(row["stock_on_hand"]) < int(row["restock_level"]):
                low_stock.append(row["item"].strip())

    top_item = min(quantities, key=lambda item: (-quantities[item], item)) if quantities else None
    return {
        "date": report_date,
        "revenue_kes": revenue,
        "transactions": len(transaction_ids),
        "top_item": top_item,
        "top_item_quantity": quantities.get(top_item, 0),
        "low_stock": sorted(low_stock),
    }


def build_message(report, sender, recipient):
    top_item = report["top_item"] or "No sales recorded"
    low_stock = ", ".join(report["low_stock"]) or "None"
    date_label = report["date"].strftime("%B %d, %Y")
    revenue = f"KES {report['revenue_kes']:,.2f}"
    plain_body = (
        f"Daily Sales Summary - {date_label}\n"
        f"Total revenue: {revenue}\n"
        f"Transactions: {report['transactions']}\n"
        f"Top-selling item: {top_item} ({report['top_item_quantity']} sold)\n"
        f"Below restock level: {low_stock}"
    )
    html_body = (
        "<html><body><h2>Daily Sales Summary</h2>"
        f"<p>{escape(date_label)}</p><table border='1' cellpadding='8'>"
        f"<tr><th>Total revenue</th><td>{escape(revenue)}</td></tr>"
        f"<tr><th>Transactions</th><td>{report['transactions']}</td></tr>"
        f"<tr><th>Top-selling item</th><td>{escape(top_item)} ({report['top_item_quantity']} sold)</td></tr>"
        f"<tr><th>Below restock level</th><td>{escape(low_stock)}</td></tr>"
        "</table></body></html>"
    )
    message = MIMEMultipart("alternative")
    message["Subject"] = f"Daily Sales Summary - {report['date'].isoformat()}"
    message["From"] = sender
    message["To"] = recipient
    message.attach(MIMEText(plain_body, "plain"))
    message.attach(MIMEText(html_body, "html"))
    return message


def send_email(report, recipient):
    sender = os.environ.get("GMAIL_ADDRESS")
    app_password = os.environ.get("GMAIL_APP_PASSWORD")
    if not sender or not app_password:
        raise ValueError("Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env.")
    message = build_message(report, sender, recipient)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, app_password)
        refused = server.send_message(message)
        if refused:
            raise smtplib.SMTPRecipientsRefused(refused)


def run_report(recipient=None, report_date=None):
    recipient = recipient or os.environ.get("REPORT_RECIPIENT")
    if not recipient:
        raise ValueError("Set REPORT_RECIPIENT in .env or pass --to.")
    report = calculate_daily_metrics(report_date)
    send_email(report, recipient)
    logging.info("SMTP accepted daily report for %s", report["date"])
    return report


def scheduled_job():
    try:
        run_report()
    except Exception:
        logging.exception("Daily report failed")


def preview_report(report):
    print(f"Daily Sales Summary - {report['date']:%B %d, %Y}")
    print(f"Total revenue: KES {report['revenue_kes']:,.2f}")
    print(f"Transactions: {report['transactions']}")
    top_item = report["top_item"] or "No sales recorded"
    print(f"Top-selling item: {top_item} ({report['top_item_quantity']} sold)")
    print(f"Below restock level: {', '.join(report['low_stock']) or 'None'}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Email the shop's daily sales summary.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="Print today's report without sending email.")
    mode.add_argument("--send-now", action="store_true", help="Send today's report immediately.")
    parser.add_argument("--to", help="Recipient override for --send-now.")
    parser.add_argument("--env-file", type=Path, default=PROJECT_DIR / ".env")
    args = parser.parse_args(argv)
    load_dotenv(args.env_file, override=True)

    if args.preview:
        preview_report(calculate_daily_metrics())
    elif args.send_now:
        report = run_report(args.to)
        print(f"SMTP accepted the report for {args.to or os.environ['REPORT_RECIPIENT']}.")
    else:
        schedule.every().day.at("18:00").do(scheduled_job)
        logging.info("Scheduler started for 18:00 local time")
        while True:
            schedule.run_pending()
            time.sleep(30)


if __name__ == "__main__":
    main()