# PDF Document Question Answering — Client Cycle

## Stage 1: Brief Analysis

**Client problem:** Teams need to locate and summarize answers from contracts, invoices, reports, and other PDFs without manually searching every page.

**Deliverable:** A command-line Python tool that extracts selectable PDF text, retrieves relevant sections, and answers questions using Anthropic Claude.

**Success criteria:** The script accepts a real PDF path, validates the file, reports readable extraction errors, accepts questions, and does not invent answers from text that is not provided.

**Unconfirmed:** Preferred PDF types, OCR requirement, answer language, page citations, interface type, volume, budget, deadline, and approval for live API billing.

## Stage 2: Clarifying Question

Before delivery to a commercial client, confirm whether the PDF is text-based or scanned, whether OCR is required, whether page citations are necessary, and whether a command-line or browser interface is required.

**Assumption:** The first version handles text-based PDFs through a command-line interface and requires Anthropic API access.

## Stage 3: Proposal

Hello,

I will build a PDF question-answering tool that accepts a PDF supplied by the user, extracts its selectable text, identifies relevant sections, and generates concise answers grounded in the document. It will include setup instructions, interactive and single-question modes, and validation for common file failures.

**Deliverables:** Working script, setup guide, unit tests, and delivery instructions.

**Fee and timeline:** Illustrative only; quote after confirming file types, interface, OCR needs, usage volume, and API ownership.

The first version will not perform OCR, index documents permanently, or accept PDF files through a web upload interface.

## Stage 4: Scope

**Included:** PDF validation and text extraction, chunking, relevant-chunk ranking, grounded question answering, interactive and one-question usage, and automated offline tests.

**Not included:** OCR for scanned PDFs, vector database storage, multi-PDF search, browser interface, document upload security, permanent chat history, or page-level citations.

**Client provides:** Representative PDFs, written acceptance questions, approved interface format, and Anthropic API access and credits.

## Stage 5: Build and Validation

- Replaced hard-coded lesson filenames with a required PDF path or interactive prompt.
- Split extracted text into bounded chunks and ranked relevant sections.
- Added missing file, invalid extension, encrypted PDF, and no-text handling.
- Added tests for chunking, relevance, missing PDFs, and missing API configuration.

## Stage 6: Delivery Message

The PDF Document Question Answering tool is ready for review. Test it with a text-based PDF and an agreed set of questions. The included README explains setup and usage.

Live responses require a valid Anthropic API key and available account credits. Scanned PDFs are not supported unless OCR is added.

## Stage 7: Revision Response

OCR, a browser or desktop interface, permanent indexing, multi-document search, and page citations are separately scoped features rather than corrections to the agreed text-based command-line tool. Each change requires a revised quote and timeline.
