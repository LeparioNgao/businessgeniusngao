# Client Cycle — Eldoret Hardware Credit Balance Tool

- Problem: Customer balances are searched manually in a notebook.
- Deliverable: A local browser tool plus JSON API for balance lookup.
- Deadline: Today's productizing exercise.
- Budget: KES 25,000 proposed setup price.
- Assumptions: The client will use a small local CSV and names are unique.
- Packaged deliverables: `config.env`, `customer_balances.csv`, `SETUP.md`, launch scripts, README, tests, and service description.
- Validation: Required name, long name, unknown customer, missing file, duplicate customer, invalid balance, whitespace, special-character, repeated-call, malformed-header, and transient CSV-read cases handled with clear messages and automated tests.
- Reliability: CSV reads retry transient OSError failures with exponential backoff; lookup and setup failures are timestamped in `app.log` with a safe input preview.
- Status: Ready for local client delivery.
- Revision boundary: CSV content corrections and simple balance lookup bugs are support issues; database, hosting, authentication, and account-update work require a revised quote.
