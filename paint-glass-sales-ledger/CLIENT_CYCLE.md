# Client Cycle — Peka Glassmart and Paints Shop

- Problem: Keep customer contacts, shop sales, payments, and amounts still owed together.
- Deliverable: A single-computer browser app with a customer register and sale/payment ledger, readable README, tests, and a feedback form.
- Deadline: Shop demonstration planned for Monday, 4 January 2027; the owner's test results are still pending.
- Budget: Complimentary feedback pilot, KES 0; production features and ongoing support require a separate quote.
- Access assumption: Local browser on the shop computer only. No public hosting, LAN sharing, or cloud storage.
- Data assumption: Whole KES amounts, one staff member at a time, optional email, and owner-approved test data.
- Success criteria: Add a customer, record a sale and initial payment, record a later payment, and verify the calculated remaining balance.
- Client responsibility: Schedule and conduct an unassisted test; decide whether real data may be used; protect the computer and back up its local database.
- Validation: 22 automated cases cover normal flow, input errors, overpayment, unknown customer, CSRF rejection, escaping, persistence after app restart, daily dashboard totals, customer search data, and database failure. A browser smoke test with fictional data recorded a KES 10,000 sale, KES 3,000 initial payment, and KES 2,500 later payment; the displayed remaining balance was KES 4,500.
- Client test status: Planned for Monday, 4 January 2027; not yet performed. `PILOT_FEEDBACK.md` is provided to capture the real shop session without pretending a user test occurred.
- Revision boundary: Defects in the listed pilot workflow are fixes; features excluded in `SCOPE.md` will be acknowledged and separately quoted.
- One-more-day backlog: Editable customer contacts, transaction corrections/reversals, export/printable receipts, inventory, user accounts, secure multi-device hosting, and backup automation.
- Handover answers: Data stays in a local SQLite file; access is limited to the shop computer; backup requires stopping the app and copying the database; emails are saved but not sent; payments are recorded only, never processed; use fake details for the first demonstration.
