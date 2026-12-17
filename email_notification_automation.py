import csv, logging, os, smtplib, time, schedule
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from html import escape
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(filename="email_log.txt", level=logging.INFO,
                    format="%(asctime)s | %(message)s")

SALES_FILE = Path(__file__).with_name("sales_records.csv")

def fetch_monthly_sales():
    today = date.today()
    month = today.strftime("%Y-%m")
    sales = {}
    with SALES_FILE.open(newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            if row["date"].startswith(month):
                totals = sales.setdefault(row["county"], {"orders": 0, "revenue": 0})
                totals["orders"] += int(row["orders"])
                totals["revenue"] += int(row["revenue_kes"])
    return today.strftime("%B %Y"), sales


def send_html_report(to, month, sales):
    rows = "".join(
        f'<tr><td>{escape(county)}</td><td>{totals["orders"]:,}</td>'
        f'<td>KES {totals["revenue"]:,}</td></tr>'
        for county, totals in sorted(sales.items())
    ) or '<tr><td colspan="3">No sales recorded.</td></tr>'
    html_body = (
        '<html><body><h2>Monthly Sales Report</h2>'
        f'<p>{month}</p>'
        '<table border="1" cellpadding="8" style="border-collapse:collapse;">'
        '<tr><th>County</th><th>Orders</th><th>Revenue (KES)</th></tr>'
        f'{rows}</table></body></html>'
    )
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Monthly Sales Report - {month}"
    msg["From"] = os.environ["GMAIL_ADDRESS"]
    msg["To"] = to
    msg.attach(MIMEText(html_body, "html"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
        server.send_message(msg)

def daily_report_job():
    try:
        month, sales = fetch_monthly_sales()
        send_html_report(os.environ["REPORT_RECIPIENT"], month, sales)
        logging.info("Monthly report sent for %s", month)
    except Exception:
        logging.exception("Daily report failed")


if __name__ == "__main__":
    schedule.every().day.at("08:00").do(daily_report_job)
    while True:
        schedule.run_pending()
        time.sleep(60)