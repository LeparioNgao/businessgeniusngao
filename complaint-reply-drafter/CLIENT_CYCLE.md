# Reply Desk — Client Cycle

## Brief analysis

- Problem: Small Nairobi businesses spend too long composing calm, professional complaint responses.
- Users: Shop, courier, accommodation, and restaurant staff handling customer messages.
- Deliverable: A web page that accepts a complaint and returns an editable AI-generated reply draft.
- Deadline: Not specified; assume a working portfolio prototype in this delivery cycle.
- Budget: Not specified; use KES 15,000 as an illustrative one-time price for a branded client setup.
- Success criteria: The live page loads, and three varied complaints each return a polite draft with an acknowledgement and practical next step.
- Unclear: Preferred AI provider, business-specific policies, hosting plan, and retention requirements.

## Clarifying question and assumption

Question: Is OpenAI an acceptable model provider for the prototype? Assumption: Use OpenAI's API, with the key entered directly in Render and never committed to Git. The app drafts only and does not send or store messages.

## Delivery status

The service is implemented and automated tests cover three complaint types using mocked model responses. Live deployment and live-model verification remain pending until an OpenAI key and Render service are configured.