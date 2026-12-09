# Kiambu Poultry Egg Log — Client Cycle

## Brief analysis

- Problem: Daily egg totals are sent in WhatsApp and manually added on Saturday.
- Deliverable: REST API plus a browser form and live records table.
- Deadline: End of the exercise period.
- Budget: Complete browser build/deploy at KES 25,000; monthly support KES 4,000–6,000.
- Unclear requirements: persistence, hosting, authentication, and future reporting.

## Assumptions

- In-memory storage is acceptable for this exercise.
- Shed names are free-text strings.
- Dates use ISO format: `YYYY-MM-DD`.
- Counts are non-negative whole numbers.
- Restarting the server clears records.

## Delivery

The package includes source code, automated tests, setup instructions, commercial estimates, and revision guidance.

## Revision rule

Fixes to agreed validation and endpoint behaviour are covered by the acceptance review. New persistence, authentication, reporting, or integration work is separately quoted.
