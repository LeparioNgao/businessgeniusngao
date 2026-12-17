# Proposal: Daily Sales Email Report

Hello,

Your shop needs a quick, dependable view of the day's trading without manually adding up the cashier's sales. I propose a small Python service that reads the daily sales CSV and current stock CSV, calculates the requested figures, and emails a formatted summary at 6:00 PM.

The report will include total revenue, distinct transaction count, the top-selling item by units sold, and a list of products whose stock is below their reorder threshold. The deliverables are the script, sample CSV templates, HTML and plain-text email formats, a manual preview and send command, scheduled execution, setup instructions, and automated tests.

**Sample fee:** KES 18,000 as a one-off build and handover fee. An optional KES 3,000 monthly support retainer can cover agreed maintenance; it is not required to run the script.

**Timeline:** Three working days after approval, receipt of representative CSV files, and confirmation of the email account and recipient. **Payment:** KES 9,000 deposit to begin and KES 9,000 on delivery confirmation.

This estimate assumes the cashier can include a transaction ID, item, quantity, unit price, and date in each sales row, and the owner can provide current stock and reorder levels. The schedule runs on an always-on computer supplied by the client. POS integration, cloud hosting, automatic inventory updates, and guaranteed inbox delivery are excluded. The prices and terms are an illustrative proposal for this exercise, not an agreed engagement.

Please confirm the CSV format and whether a warning should trigger below or at the reorder threshold before work begins.