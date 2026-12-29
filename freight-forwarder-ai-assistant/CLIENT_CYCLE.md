# Client Cycle — Portline Freight Operations Assistant

## Brief analysis

- **Client problem:** A small freight-forwarding operations team spends time searching internal procedures and service FAQs for repeat questions.
- **Deliverable:** A local Flask application that accepts office documents, retrieves relevant passages, and answers with source excerpts.
- **Client and users:** Assumed fictional Kenyan freight-forwarding SME; operations staff are the primary users.
- **Deadline:** Not supplied. Proposal assumption: five working days after written scope approval and receipt of approved sample material.
- **Budget:** Not supplied. Proposal contains an illustrative KES estimate, not an accepted quote.
- **Success criteria:** Staff can load documents, ask a supported question, inspect source excerpts, remove a file, and see a clear response when no evidence is found.
- **Unclear requirements:** Actual document types and volume, user count, confidentiality class, access controls, retention period, hosting, identity management, and approved AI provider.

## Clarifying question

Will the assistant handle confidential customer shipment records, or only internal procedures and service FAQs?

**Assumption used for this package:** Fictional sample content and non-confidential documents only; this local demonstration is not approved for real customer records.

## Proposal and scope

See [PROPOSAL.md](PROPOSAL.md) and [SCOPE.md](SCOPE.md). The business name, commercial figures, and sample content are illustrative because no real client brief or acceptance was provided.

## Build and validation

- Flask UI, document extraction, lexical passage retrieval, and optional OpenAI-backed question answering.
- Offline excerpt mode supports testing without credentials.
- Ten automated tests cover normal and failure paths, including PDF and DOCX extraction; the API tests use Flask's test client.
- A nonproduction Render demo is deployed. Production access controls and an external provider call were not included in validation.

## Delivery and sign-off

See [DELIVERY_MESSAGE.md](DELIVERY_MESSAGE.md). Written client sign-off remains outstanding; no real client engagement is represented by this portfolio package.

## Revision handling

See [REVISION_RESPONSE.md](REVISION_RESPONSE.md). In-scope defects are distinguished from new features and deployment requirements.