# Proposal — Kiambu Poultry Egg Log API

## Client problem

A poultry farmer in Kiambu with three sheds currently sends egg counts through WhatsApp and adds them manually at the end of the week.

## Proposed deliverable

A small REST API that accepts daily egg records for named sheds and returns all records with a running total.

## Included scope

- `POST /api/eggs` to log shed, date, and egg count.
- `GET /api/eggs` to return records and the running total.
- In-memory data storage.
- Input validation and clear error responses.
- Automated tests and curl examples.
- README setup and usage instructions.

## Commercial terms

- Build and deployment: KES 18,000.
- Monthly operations and support: KES 3,500.
- Delivery: within the agreed exercise week.
- Payment terms: 50% deposit before work and 50% on acceptance.

## Assumptions

- The first version may lose data when the server restarts.
- The API will run on a basic hosted environment.
- There is no WhatsApp, database, login, reporting dashboard, or scheduled backup requirement in this version.
