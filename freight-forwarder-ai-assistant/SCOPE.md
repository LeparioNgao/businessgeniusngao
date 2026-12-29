# Project Brief and Scope — Portline Freight Operations Assistant

**Simulated client brief for a portfolio project. The client, price, and terms below are illustrative and are not an accepted contract.**

## Project Brief

| Item | Agreement basis |
| --- | --- |
| Client | Tawi Freight Services, a fictional Kenyan freight forwarder |
| Problem | Operations staff spend time searching several procedure and FAQ files for routine answers, and need to see where an answer came from. |
| Solution | A Flask document assistant that searches uploaded files, answers from relevant passages when an OpenAI key is configured, and shows the matching sources. |
| Users | One operations team using one application workspace. |
| Deliverables | Render-hosted portfolio demo; Flask source; PDF, DOCX, and TXT extraction; source-grounded Q&A and offline excerpt mode; fictional sample files; tests; setup and handover documents. |
| Timeline | Five working days after written scope approval and receipt of approved sample files. |
| Fixed project fee | KES 45,000 one time. OpenAI usage and third-party hosting charges are separate. |

## Daily Milestones

| Day | Milestone | Done when |
| --- | --- | --- |
| 1 | Confirm workflow, document examples, data classification, and environment | Client-approved searchable sample files and written scope are available; key requirements and exclusions are recorded. |
| 2 | Build document intake and retrieval | Supported files upload, extract, list, remove, and return relevant passages for a test question. |
| 3 | Complete assistant workflow and interface | The app answers from retrieved evidence when configured, labels sources, and shows excerpts; offline mode works without a key. |
| 4 | Validate failure cases and deployment | Automated tests pass; unsupported, empty, unreadable, and unmatched inputs get clear outcomes; the nonproduction demo is checked on Render. |
| 5 | Package and hand over | README and delivery notes are complete; the client can run the app and confirm acceptance against the criteria below. |

## Included

- One responsive Flask application and one in-memory workspace.
- Upload and removal of searchable PDF, DOCX, and UTF-8 TXT documents, with a 10 MB request limit.
- Text extraction, overlapping passages, lexical ranking, and up to four retrieved passages per question.
- Optional OpenAI-backed answers constrained to retrieved passages, with source labels, filenames, and visible excerpts.
- Offline mode that returns matching excerpts without making an AI API call.
- Fictional freight operations guide and customer FAQ with a sample loader.
- Input validation, readable errors, runtime logging, environment template, automated tests, setup instructions, and one nonproduction Render demo deployment.
- One correction round for reproducible defects against this agreed scope.

## Excluded

- Authentication, roles, audit trail, multi-user access, or tenant isolation.
- Production deployment, availability guarantees, TLS or domain configuration, backups, shared storage, or persistent document retention.
- OCR for scanned files, embeddings/vector search, persistent conversation history, or large-scale indexing.
- Carrier, customs, email, ERP, or CRM integrations, and live shipment-status lookup.
- Legal, customs, tax, tariff, or regulatory determinations; correctness guarantees for generated answers.
- Ongoing support or monitoring. These can be quoted separately.

## Three Main Risks and Mitigations

1. **Document quality and coverage:** Scanned PDFs, inconsistent wording, or missing policies can prevent useful retrieval. Client supplies representative searchable sample files on Day 1; scanned-document OCR is excluded; the assistant says when no relevant source is found.
2. **AI reliability and provider cost:** A generated answer can misread evidence, and API calls may incur charges. The assistant is instructed to use retrieved passages only, displays those passages for review, has an offline test path, and requires human verification before operational action. Provider charges are separate.
3. **Data handling and scope changes:** The app has no authentication and keeps document text in process memory. Only approved non-confidential material is permitted for the demo. Access controls, durable storage, or new integrations require written change approval and a separate estimate before work starts.

## Client Responsibilities

- Confirm whether the intended documents contain confidential customer or shipment data.
- Supply approved, searchable, non-confidential examples and identify the intended users and priority questions.
- Provide an authorized OpenAI API key if generated answers are required; never send the key in chat or commit it to Git.
- Review answers against original documents and verify operational decisions with qualified staff.
- Confirm scope and acceptance in writing. Silence is not sign-off.

## Assumptions and Acceptance

- This is a simulated project brief; Tawi Freight Services and the included documents are fictional.
- The app runs as one process. Uploaded content is held in memory and clears when the process restarts; the demo is not approved for confidential records.
- Scope is accepted when the user can load or upload a supported file, ask a supported question, inspect matching source excerpts, remove a file, and receive a clear outcome for unsupported input or no matching evidence.
- With an OpenAI key, the answer must include source labels tied to the returned passages. Without a key, offline excerpts are the expected behavior.
- The client confirms acceptance in writing. One in-scope defect correction round is included; enhancements and changed requirements are separately estimated.

## Illustrative Commercial Terms

- Fee: KES 45,000 one time; no recurring support is included.
- Deposit: KES 22,500 before the engagement starts; balance of KES 22,500 before final handover.
- Schedule: five working days from written approval and receipt of approved sample files.
- OpenAI, hosting, and other third-party usage charges are paid separately by the client.
- Changes outside this scope require written approval and a separate quote.

## Sign-off Template

Hello Tawi Freight Services,

As agreed, this project covers the Portline freight document assistant described above, including the listed document formats, source-grounded answers, offline excerpt mode, sample files, tests, and handover materials. Authentication, OCR, production data storage, and external system integrations are excluded.

Timeline: five working days from written approval and receipt of approved sample files. Fee: KES 45,000 one time, with a KES 22,500 deposit before work starts and the balance before handover. OpenAI and hosting charges are separate.

Please reply **Confirmed** to approve this scope before client-specific work begins.