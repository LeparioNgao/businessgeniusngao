# Proposal — Eldoret Hardware Credit Balance Tool

## Client problem
The shop checks customer credit balances through manual notebook records, making searches slow and inconsistent.

## Deliverable
A local, client-configurable balance lookup application with a browser interface and JSON API.

## Agreed scope
- Editable `customer_balances.csv` data file
- Optional customer email column and a staff-triggered payment reminder draft in the computer's email app
- Shop name and runtime settings in `config.env`
- Customer name validation and plain-language errors
- Three-step setup documentation and Windows/macOS launch scripts
- Local README and one-month support

## Assumptions
The client starts with a small, local customer list and will provide a CSV-compatible balance export. Customer email addresses must be confirmed by the client and customers; unknown addresses remain blank. Internet hosting and database migration are not included.

## Timeline
- Day 1: Confirm the client CSV format and setup assumptions.
- Day 2: Build and verify the customer lookup core.
- Day 3: Add and test friendly validation and setup errors.
- Day 4: Complete reliability and delivery checks.
- Day 5: Package documentation and hand over locally.

## Main risks
- **Data access:** The CSV may use inconsistent names or invalid values. Mitigation: validate headers and values before startup and ask for a sample export first.
- **Scope creep:** Account updates or hosting may be requested mid-project. Mitigation: keep changes outside the signed scope and quote them separately.
- **Technical failure:** The shop may lose a configuration or have a file locked by Excel. Mitigation: provide launch scripts, setup instructions, logs, and retry behavior.

## Price
KES 25,000 setup.

## Exclusions
Automatic or bulk email sending, email tracking, database hosting, authentication, payment processing, account updates, and production deployment are separately quoted.

## Sign-off
Please reply "Confirmed" to approve this deliverable, timeline, price, and exclusions before work or revision begins.
