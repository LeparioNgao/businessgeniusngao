# Pilot Scope — Peka Glassmart and Paints Shop

## Included

- A browser page served on `127.0.0.1` on one shop computer.
- Customer name, phone number, and optional email address.
- Sale amount, amount paid immediately, and optional sale note.
- Later customer payments with optional notes.
- Automatically calculated per-customer and total outstanding balances.
- Dashboard summary for customers, current balances, today's sales, and today's payments.
- Customer list search by name, phone number, or email.
- Recent sale/payment history; entries are retained as a ledger and cannot be edited or deleted in this pilot.
- Input checks, clear validation messages, local SQLite storage, and plain-language database error guidance.
- Setup/run instructions, Windows/macOS launch scripts, automated tests, and an observation form for the shop test.
- Complimentarily supplied feedback pilot; no hosting or ongoing support is included.

## Not included

- Public internet hosting, access from other computers, cloud sync, user accounts, or remote backups.
- Inventory, product catalogues, invoices/receipts, tax, accounting exports, or financial reporting beyond current balances and recent activity.
- M-Pesa, card, bank, email, or SMS integrations.
- Editing/deleting customers or correcting a saved transaction.
- Multiple simultaneous users, mobile apps, migration of paper records, training, or production support.

## Assumptions and client responsibilities

- The shop has one computer with Python installed and a modern browser.
- Amounts are entered as whole Kenyan shillings.
- One person records activity at a time.
- The shop owner approves any use of real customer names or contact details and keeps the computer account private.
- The owner makes a secure backup by stopping the app and copying the database file.
- The owner schedules an unassisted pilot session and records observations in `PILOT_FEEDBACK.md`.

## Commercial terms and dates

- Pilot fee: **KES 0**, complimentary and feedback-only.
- Deposit and balance: none for this pilot.
- Start: local pilot build in this delivery.
- Delivery: browser app and documentation prepared before the shop demonstration planned for Monday, 4 January 2027.
- No paid hosting, subscription, or continuing maintenance is included.
- New features or production use after the pilot are reviewed and separately quoted before work begins.

## Acceptance for the pilot

The owner should be able to add a customer, record a sale with an amount paid immediately, add a later payment, and see the correct remaining balance. The owner can then decide whether the workflow fits the shop and submit written feedback. Do not treat silence or this demo as approval to use real customer records.
