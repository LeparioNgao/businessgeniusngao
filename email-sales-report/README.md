# Daily Sales Email Report

A small retail shop's daily summary, built from its sales CSV and current inventory CSV. The report shows total revenue, distinct transactions, the top-selling item by units sold, and items below their restock levels.

## Setup

```bash
cd email-sales-report
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set `GMAIL_ADDRESS`, a Gmail App Password without display spaces, and `REPORT_RECIPIENT` in `.env`. Never commit `.env`; the project `.gitignore` excludes it.

The sample sales file contains 12 item lines across 10 transactions. Replace its illustrative records with the cashier's daily rows, keeping the headers `date,transaction_id,item,quantity,unit_price_kes`. Update `inventory.csv` with each item's current stock and reorder threshold.

## Run

Preview today's metrics without sending mail:

```bash
python email_sales_report.py --preview
```

Send today's report immediately to the configured recipient:

```bash
python email_sales_report.py --send-now
```

Start the scheduler, which sends at 6:00 PM local time:

```bash
python email_sales_report.py
```

The scheduler must stay running and the computer must remain awake and connected. Use a host that stays on for unattended operation. `email_log.txt` records SMTP acceptance or errors; SMTP acceptance is not proof the message reached the inbox.

## Test

```bash
python -m unittest discover -s tests -v
```

Tests verify the sample totals, no-sales day, invalid quantities, HTML fields, and SMTP behavior with the network mocked. No test sends email.

For the sample day, the expected report is KES 3,410.00 revenue, 10 transactions, Maize flour 2kg as the top-selling item (5 units), and three low-stock items: Bread, Cooking oil 1L, and Maize flour 2kg.

## Commercial Estimate

For a shop owner, I would quote **KES 18,000 as a one-off build and handover fee**, not require a monthly retainer to use the script. An optional **KES 3,000/month support retainer** could cover agreed maintenance and CSV or schedule adjustments. These are sample exercise prices, not an accepted client quote. Hosting, POS integration, inventory updates, and guaranteed email delivery are excluded.

## Limitations

- Sales and inventory are illustrative; replace them with verified business records before use.
- Revenue assumes each row's unit price applies to every unit in its quantity.
- Transactions are counted by distinct `transaction_id` values.
- An item is flagged only when current stock is strictly below its restock level.
- The scheduler runs only while the process is active; deployment on an always-on host is not included.