# PDF Document Question Answering

A Python tool that extracts selectable text from a PDF, splits it into chunks, finds sections relevant to a question, and asks Claude to answer using only that text.

## Problem

Clients and teams often need answers from contracts, invoices, reports, and other documents without manually searching every page.

## Deliverable

- PDF text extraction and page validation
- Text chunking and relevant-chunk selection
- Interactive and one-question command-line modes
- Clear handling for missing, encrypted, and scanned PDFs
- Mocked and offline unit tests

## Setup

```bash
cd working-with-documents
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Set `ANTHROPIC_API_KEY` in a `.env` file in the repository root:

```text
ANTHROPIC_API_KEY=your_key_here
```

Never commit `.env` or an API key. Anthropic API usage may require a funded account.

## Run

Interactive mode:

```bash
python working_with_documents.py path/to/document.pdf
```

One-question mode:

```bash
python working_with_documents.py path/to/document.pdf "What are the payment terms?"
```

Scanned PDFs require OCR before text extraction. This first version does not perform OCR.

## Test

```bash
python -m unittest test_working_with_documents.py -v
```

The fake-prompt test uses a mocked Anthropic response, so it does not call the network or require API credits. It demonstrates the question flow using a sample supplier document and prints the simulated answer.

## Limitations

- Answers depend on selectable PDF text.
- Complex questions may require more advanced retrieval or page-level embeddings.
- Live answers require network access and Anthropic API credits.
