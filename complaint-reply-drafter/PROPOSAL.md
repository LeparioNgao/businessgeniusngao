# Proposal — Reply Desk Complaint Response Drafter

Small businesses often need to answer customer complaints while handling deliveries, bookings, and day-to-day operations. A rushed reply can sound dismissive, while writing each response from scratch takes valuable time. Reply Desk gives staff a calm first draft they can review and personalize before sending.

## Proposed approach

I will deliver a compact web tool with one complaint text box and one Generate Reply action. A Flask backend will send the message to OpenAI and return a concise draft on the same page. The draft will acknowledge the issue, use a polite tone, and suggest a clear next step. It will not assign blame, invent compensation or delivery commitments, or send messages automatically.

## Deliverables

- Responsive web interface and Flask API.
- Input validation and helpful error states.
- Secure API-key configuration through Render environment variables.
- Automated tests for three complaint scenarios and failure cases.
- README with setup, deployment, live URL, limitations, and pricing.
- Render deployment after the client supplies the OpenAI API key and confirms the service settings.

## Price and timeline

The portfolio prototype is prepared for deployment in this delivery cycle. A branded single-business version is estimated at **KES 15,000**, delivered within **two business days** after receiving brand assets and the client's response-policy preferences. This estimate excludes OpenAI usage fees and ongoing hosting/support.

## Assumptions and terms

The client supplies an OpenAI API key and reviews every draft before sending. Complaint messages are not persisted by this application, but are transmitted to OpenAI for generation. The illustrative client price assumes 50% at kickoff and 50% on acceptance. Persistent storage, WhatsApp integration, staff accounts, multiple business profiles, and automatic sending are outside this scope and will be quoted separately.

To proceed with a branded version, confirm the business name, visual assets, preferred tone, and any approved next-step language.