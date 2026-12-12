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

The API and browser dashboard run at `http://127.0.0.1:5000`.

Open `/` in your browser to use the egg tracker. Enter a shed name, date, and egg count, then submit. The JavaScript interface posts the record, calls `GET /api/eggs`, and redraws the records table and running total without reloading the page.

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

## Deploy to Render

Create a separate Render Web Service from the `LeparioNgao/businessgeniusngao` GitHub repository and set its **Root Directory** to `kiambu-poultry-egg-api`.

- Runtime: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Environment variables: none required

The API stores records in memory, so records are cleared whenever the service restarts. Do not use this version for permanent production records.

## Live Demo

The Render URL will be added here after the service is created and its deployed endpoints are verified.

## Browser workflow

1. Open `http://127.0.0.1:5000/`.
2. Enter a shed name, date, and egg count.
3. Click **Submit**.
4. Confirm the success message, running total, and updated table.
5. Repeat for at least two sheds to verify live updates.

## Suitable Kenyan small businesses

| Business | How the tracker helps | Practical starting price |
|---|---|---:|
| Poultry farms with one to ten sheds | Replace WhatsApp totals with daily shed records and weekly egg totals | KES 25,000–45,000 for a customized setup |
| Dairy farms | Adapt the entry fields for litre counts and morning/evening sessions | KES 30,000–55,000 |
| Greenhouses and horticulture farms | Log harvest quantities by plot or crop type | KES 25,000–50,000 |
| Small cold-chain depots | Record daily stock movements and spot discrepancies | KES 35,000–60,000 |

A useful starting price for this complete egg log and browser interface is **KES 25,000 for a local/small-host deployment**. Budget **KES 4,000–6,000 per month** for hosting, backup, support, and small configuration changes. Database persistence and authentication should be quoted separately.

## Scope

- Stores records only in memory.
- Restarting the server clears all records.
- Covers the browser dashboard, POST logging, and GET record retrieval.
- No database, WhatsApp integration, authentication, weekly reports, or shed deletion/editing is included in this version.

## Commercial estimate

- **Build and deploy:** KES 25,000 for the Flask API, browser form, live table, and deployment to a single small-host environment.
- **Monthly operation and support:** KES 4,000–6,000 per month for uptime monitoring, routine fixes, hosting support, and small configuration requests.

A database-backed persistent version is a separately quoted feature.
