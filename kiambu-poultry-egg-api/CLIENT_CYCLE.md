# Kiambu Poultry Egg Log — Client Cycle

## Brief analysis

- Problem: Daily egg totals are sent in WhatsApp and manually added on Saturday.
- Deliverable: REST API with POST and GET egg endpoints.
- Deadline: End of the exercise period.
- Budget: Build/deploy KES 18,000; monthly operations KES 3,500.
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
