# Client Cycle

## Brief

A Nairobi retail shop owner wants a daily email summary at 6:00 PM using the cashier's sales CSV. Required figures are total revenue, distinct transaction count, top-selling item, and a low-stock flag.

**Deliverable:** A Python script, CSV input examples, HTML email, scheduling, setup documentation, and tests.

**Unconfirmed:** Client budget and delivery date were not supplied. The cashier must provide transaction IDs and the owner must provide current stock and reorder levels.

## Clarifying Question

Should the restock warning trigger when stock is below the reorder level, or when it reaches that level?

**Assumption:** Trigger only below the threshold; interpret one CSV row as an item line and count transactions by distinct transaction ID.

## Proposal and Scope

See [PROPOSAL.md](PROPOSAL.md) and [SCOPE.md](SCOPE.md). Pricing and timeline are illustrative until approved by a real client.

## Build and Validation

- Separate project folder, sample sales and inventory CSV files, Gmail SMTP sender, and 6:00 PM local scheduler.
- Offline preview plus tests for calculations, empty days, invalid quantities, email fields, and mocked SMTP.
- A live inbox check requires the client to confirm receipt; credentials and sample records are not production data.

## Delivery

See [DELIVERY_MESSAGE.md](DELIVERY_MESSAGE.md). Out-of-scope requests are handled as described in [REVISION_RESPONSE.md](REVISION_RESPONSE.md).