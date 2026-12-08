# Kiambu Poultry Egg Log API

A REST API for logging daily egg production from three poultry sheds. It provides one endpoint for creating records and one endpoint for viewing all records with a running total.

## Requirements

- Python 3.10 or newer
- Flask

## Run locally

```bash
cd kiambu-poultry-egg-api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

The API runs at `http://127.0.0.1:5000`.

## API

### Log eggs

`POST /api/eggs`

```json
{
  "shed": "Shed A",
  "date": "2026-12-07",
  "count": 120
}
```

### Get records and running total

`GET /api/eggs`

Example response:

```json
{
  "records": [
    {"id": 1, "shed": "Shed A", "date": "2026-12-07", "count": 120}
  ],
  "running_total": 120
}
```

## Test with curl

Run these after starting the server:

```bash
curl -X POST http://127.0.0.1:5000/api/eggs -H "Content-Type: application/json" -d '{"shed":"Shed A","date":"2026-12-07","count":120}'
curl -X POST http://127.0.0.1:5000/api/eggs -H "Content-Type: application/json" -d '{"shed":"Shed B","date":"2026-12-07","count":95}'
curl -X POST http://127.0.0.1:5000/api/eggs -H "Content-Type: application/json" -d '{"shed":"Shed A","date":"2026-12-08","count":130}'
curl -X POST http://127.0.0.1:5000/api/eggs -H "Content-Type: application/json" -d '{"shed":"Shed C","date":"2026-12-08","count":110}'
curl http://127.0.0.1:5000/api/eggs
```

The final response should contain four records and a `running_total` of `455`.

## Automated tests

```bash
python3 test_app.py
```

## Scope

- Stores records only in memory.
- Restarting the server clears all records.
- Covers POST and GET egg logging only.
- No database, WhatsApp integration, authentication, weekly reports, or shed deletion/editing is included in this version.

## Commercial estimate

- **Build and deploy:** KES 18,000 for this REST API scope and deployment to a single small-host environment.
- **Monthly operation and support:** KES 3,500 per month for uptime monitoring, routine fixes, and small configuration/support requests.

A database-backed persistent version is a separately quoted feature.
