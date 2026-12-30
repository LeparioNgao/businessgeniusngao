# Client Cycle — Eldoret Hardware Credit Balance Tool

- Problem: Customer balances are searched manually in a notebook.
- Deliverable: A local browser tool plus JSON API for balance lookup.
- Deadline: Today's productizing exercise.
- Budget: KES 25,000 proposed setup price.
- Assumptions: The client will use a small local CSV and names are unique.
- Packaged deliverables: `config.env`, `customer_balances.csv`, `SETUP.md`, launch scripts, README, tests, and service description.
- Validation: Required name, long name, unknown customer, missing file, duplicate customer, invalid balance, whitespace, special-character, repeated-call, malformed-header, and transient CSV-read cases handled with clear messages and automated tests.
- Core data check: Five sample customers total KES 66,650; David Otieno is highest at KES 24,000 and Grace Mwikali is lowest at KES 5,600.
- Day 2 build milestone: Customer lookup with CSV loading is the working core; setup, validation, and logging support the core instead of replacing it.
- Risk 1 — data quality: CSV headers and values are validated before startup; sample export issues should be confirmed before delivery.
- Risk 2 — scope creep: Search, lookup, local configuration, setup, and error handling remain the agreed build; account updates and reporting are later work.
- Risk 3 — local reliability: Startup and read failures are friendly and logged; the shop restarts the tool after editing the CSV.
- Progress note: The core lookup works with all five sample records. A staff-reviewed email-draft option is included; automatic sending and account updates remain out of scope.
- Email reminder addition: Staff can open a prefilled draft for a customer with a positive balance and a recorded address; staff verify and send it manually. Sample email cells stay blank until customer-confirmed addresses are supplied.
- Parking lot: balance totals/reporting, payment or account updates, automatic/bulk email sending and tracking, database migration, authentication, mobile/SMS access, and online hosting.
- Reliability: CSV reads retry transient OSError failures with exponential backoff; lookup and setup failures are timestamped in `app.log` with a safe input preview.
- Status: Ready for local client delivery.
- Revision boundary: CSV content corrections and simple balance lookup bugs are support issues; database, hosting, authentication, and account-update work require a revised quote.
