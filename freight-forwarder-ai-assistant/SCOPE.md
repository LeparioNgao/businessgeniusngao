# Scope — Portline Freight Operations Assistant

## Included

- Flask application with a responsive document and Q&A interface.
- Upload and remove PDF, DOCX, and UTF-8 TXT files, with a 10 MB per-request upload limit.
- Text extraction, overlapping passages, lexical ranking, and up to four retrieved source passages per question.
- OpenAI-backed answer generation constrained to retrieved material, with source labels and visible excerpts.
- Offline mode returning matching excerpts without an API call.
- Fictional sample operations guide and customer FAQ with a one-click loader.
- Request validation, readable errors, runtime logging, environment template, setup guide, and automated tests.

## Excluded

- Authentication, roles, audit trail, multi-user or multi-tenant access.
- Production deployment, TLS configuration, backups, shared storage, or persistent document retention.
- OCR, embeddings/vector search, conversational history persistence, or large-scale indexing.
- Carrier, customs, email, ERP, or CRM integrations.
- Current customs, legal, tax, tariff, or regulatory determinations.
- Any guarantee that generated answers are correct or that sources are complete.

## Client responsibilities

- Confirm whether any real customer data may be processed and approve the provider/data-handling terms before supplying it.
- Supply approved, searchable, non-confidential sample documents and identify the intended users.
- Provide an authorized OpenAI API key if generated answers are required; provider charges are separate.
- Review answers against the original source before taking operational action.

## Assumptions and acceptance

- The package uses a fictional company and sample text only.
- The target is a single local application process. Uploaded content is held in process memory and cleared on restart.
- Acceptance is demonstrated by loading a file, asking a supported question, inspecting source excerpts, removing the file, and receiving clear errors for unsupported input.
- The client confirms acceptance in writing; silence is not sign-off.

## Illustrative commercial terms

- Fee: KES 45,000 one time, subject to a real client brief and written approval.
- Deposit: 50% before work starts; balance due before handover.
- Target timeline: 3 working days after scope approval and receipt of approved materials.
- One correction round for defects in agreed behavior is included. New features or deployment requests require a separate quote.