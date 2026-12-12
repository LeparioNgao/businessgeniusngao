# Scope — Reply Desk

## Included

- One responsive page with one complaint text area and one Generate Reply button.
- One Flask endpoint that requests a professional draft from OpenAI.
- Acknowledgement, courteous tone, practical next step, no blame, and no fabricated promises as prompt requirements.
- Same-page display, loading state, validation messages, and provider-failure handling.
- Maximum complaint length of 5,000 characters.
- Environment-based API key and model configuration.
- Automated tests for three complaint categories and failure cases.
- Render deployment instructions and a README Live Demo section.

## Excluded

- Automatically sending replies to customers.
- Message history, database persistence, staff accounts, or analytics.
- WhatsApp, email, POS, courier, or booking integrations.
- Guaranteed legal, policy, or factual correctness of generated drafts.
- OpenAI usage fees, paid hosting, custom domain costs, and ongoing support.

## Client responsibilities and assumptions

- Supply a valid OpenAI API key and keep it private.
- Review each generated reply and confirm any business-specific offer or policy before sending.
- Do not submit payment credentials or sensitive personal data.
- Understand that complaint text is sent to OpenAI and is not stored by this app.
- Brand customization requires logo/colors and approved response-policy guidance.

## Commercial terms

Illustrative branded setup: KES 15,000; 50% kickoff and 50% on acceptance; two business days after required assets and policy details are received. Requests outside this scope are quoted separately.