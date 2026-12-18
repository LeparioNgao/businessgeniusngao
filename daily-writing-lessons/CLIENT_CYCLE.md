# Client Cycle

## Brief

Deliver a writing lesson by email every evening, using internet-published writing resources and a scheduled process.

**Deliverable:** A standalone Python RSS reader, daily email sender, source list, sent-link history, tests, and operating documentation.

**Unconfirmed:** Preferred genres and skill level, approved publishers, budget, deadline, and recipient were not specified.

## Clarifying Question

Which writing areas should the lessons focus on: general writing, business writing, fiction, or another topic?

**Assumption:** Start with general writing craft and two public writing-advice RSS feeds; email a source link and an original practice prompt rather than article text.

## Proposal and Scope

See [PROPOSAL.md](PROPOSAL.md) and [SCOPE.md](SCOPE.md). Price and timeline are illustrative until approved.

## Build and Validation

- Separate project folder with editable RSS sources, Gmail configuration, 18:00 Africa/Nairobi scheduling, and duplicate-link history.
- Offline tests cover selection, rendering, state persistence, and SMTP failure behavior.
- Live feed parsing is checked separately; live email confirmation requires checking the recipient inbox.

## Delivery and Revision

See [DELIVERY_MESSAGE.md](DELIVERY_MESSAGE.md) and [REVISION_RESPONSE.md](REVISION_RESPONSE.md).