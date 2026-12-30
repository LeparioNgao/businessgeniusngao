# Setup Guide

1. Download the folder and unzip it.
2. Open `config.env` and set `SHOP_NAME` and `DATA_FILE` for the shop. Keep `customer_balances.csv` beside `app.py`, or enter the full path to it.
3. Double-click `run.bat` on Windows or `run.command` on macOS. Open `http://127.0.0.1:5051`.

## Updating customer balances

Add or edit customer rows in `customer_balances.csv` using Excel or another spreadsheet editor. Include the customer's email in the `email` column if they have agreed to receive email reminders. Leave it blank if unknown. Save it as CSV, then restart the tool.

## Drafting a payment reminder

After a lookup, staff can choose **Draft payment reminder** when the customer has a positive balance and a valid email address is recorded. The app opens the computer's default email program with a polite reminder and balance filled in. Staff must review the recipient and message and send it themselves; the app does not send emails automatically. Do not enter an address unless it has been confirmed with the customer.

Do not close the terminal window while the tool is running.
