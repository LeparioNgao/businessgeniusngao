# Eldoret Hardware Credit Balance Tool

A client-ready Flask application that lets Eldoret hardware shop staff find a customer's outstanding credit balance in KES.

## What it does

- Displays a simple customer balance search page
- Reads customer names and balances from `customer_balances.csv`
- Provides a JSON lookup API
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

## API

```text
GET /api/balance?customer=John%20Kamau
```

Example response:

```json
{
  "customer": "John Kamau",
  "balance": 12500,
  "currency": "KES"
}
```

## Product and price

This is a local customer-balance lookup tool for small retail and hardware shops. It replaces manual notebook searching and repetition. See `SERVICE_DESCRIPTION.md` for the deliverable and scope.

Suggested setup price: **KES 25,000**. Database migration, authentication, hosting, and account updates are separate proposals.
