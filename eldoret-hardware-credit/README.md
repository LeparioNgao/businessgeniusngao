# Eldoret Hardware Credit Balance Tool

A client-ready Flask application that lets Eldoret hardware shop staff find a customer's outstanding credit balance in KES.

## What it does

- Displays a simple customer balance search page
- Reads customer names and balances from `customer_balances.csv`
- Provides a JSON lookup API
- Opens a prefilled payment reminder in the staff member's email app when a customer has a recorded address and positive balance
- Shows plain-language setup and file errors instead of Python traceback details
- Uses `config.env` for the shop name, CSV location, host, and port

## Setup

Follow `SETUP.md`. The short version:

1. Download and unzip this folder.
2. Edit `config.env` and `customer_balances.csv` as needed.
3. Double-click `run.bat` on Windows or `run.command` on macOS.

Open `http://127.0.0.1:5051`.

## Manual setup

```bash
python -m pip install -r requirements.txt
python app.py
```

Run tests with:

```bash
python -m pytest -q
```

## Testing and reliability

The application has automated tests for normal, missing, whitespace-only, very long, punctuation, unknown, and repeated customer searches. It also tests all five current sample records, transient CSV read failures, malformed and missing CSV files, duplicate names after punctuation normalization, invalid email addresses, negative balances, and startup-error messages.

- Customer names are limited to 100 characters and punctuation is safely normalized.
- CSV names and search terms use the same normalization, so punctuation in a name does not make a valid customer unsearchable.
- Email reminders are drafts only: staff review the address and message and manually send them. No email credentials or automatic sending are used.
- Customer email addresses are optional in the CSV; the app validates non-empty addresses and does not invent or assume missing addresses.
- CSV loading retries transient file-read errors with short exponential backoff.
- Setup and lookup failures are logged to `app.log` with timestamps and a safe input preview.
- Malformed CSVs return clear setup messages instead of application tracebacks.

## Test and handover checklist

- [x] Automated suite: 28 normal, invalid-input, edge-case, and file-failure checks pass.
- [x] Sample records can be searched and their balances match the CSV.
- [x] The local browser page and JSON lookup route return clear startup errors.
- [ ] Shop staff walkthrough recorded.
- [ ] A staff member completes the workflow without coaching; capture observations in [`PILOT_FEEDBACK.md`](./PILOT_FEEDBACK.md).
- [ ] Confirm the client's own data file and email addresses before any live use.

The staff walkthrough and unassisted user test are still to be completed in person; this package does not claim that a client has tested it.

## Core feature validation

The current sample data contains five customers with **KES 66,650** of outstanding credit in total. The largest balance is David Otieno at **KES 24,000**, and the smallest is Grace Mwikali at **KES 5,600**. This CSV is the real-data sample used to verify the lookup core before any later reporting or account-management features.

To enable reminder drafts, fill the `email` column in `customer_balances.csv` with customer-confirmed addresses. The sample addresses are intentionally blank.

## API

```text
GET /api/balance?customer=John%20Kamau
```

Example response:

```json
{
  "customer": "John Kamau",
  "balance": 12500,
  "email": "",
  "currency": "KES"
}
```

## Product and price

This is a local customer-balance lookup tool for small retail and hardware shops. It replaces manual notebook searching and repetition. See `SERVICE_DESCRIPTION.md` for the deliverable and scope.

Suggested setup price: **KES 25,000**. Database migration, authentication, hosting, and account updates are separate proposals.
