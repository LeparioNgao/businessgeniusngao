# Eldoret Hardware Credit Balance Tool

A simple Flask web app that lets staff search a customer's credit balance.

## Run locally

```bash
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5051`.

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

Run tests with `python -m pytest -q`.

I would charge an Eldoret hardware shop owner KES 25,000 for this tool.
