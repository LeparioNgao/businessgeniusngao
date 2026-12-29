# Portline Freight Operations Assistant

Portline helps a freight-forwarding team search its operating documents and get concise answers with the matching source excerpts attached. The sample company and its documents are fictional portfolio material.

## What it does

- Accepts PDF, DOCX, and UTF-8 TXT documents up to 10 MB each.
- Extracts text, divides it into overlapping passages, and ranks passages against a question.
- Uses the OpenAI API to answer from the retrieved passages and label citations such as `[S1]`.
- Displays the source filename, page or section, and matching excerpt beside each answer.
- Provides a no-key offline mode that returns matching excerpts without generating an AI summary.
- Includes fictional freight operations documents, upload and removal controls, request logging, and input-error handling.

The interface is optimized for a single local workspace. Uploaded text is held in server-process memory and is not written to disk. It is cleared when the process restarts. A multi-worker or scaled deployment is not supported by this in-memory storage design.

## Setup

Requires Python 3.10 or newer.

```bash
cd freight-forwarder-ai-assistant
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```

To enable generated answers, set `OPENAI_API_KEY` in `.env`. API usage may incur provider charges. Set `FLASK_SECRET_KEY` to a long random value before running outside a local development machine. Without a key, upload, document search, source excerpts, and the sample set still work in offline mode.

## Run

```bash
python3 app.py
```

Open <http://127.0.0.1:5000>, then load the fictional sample files or add your own. The first example question can be answered without an API key using retrieved excerpts. With a configured key, answers are generated from the best-matching passages.

Production process command:

```bash
gunicorn --workers 1 --threads 4 --bind 0.0.0.0:$PORT app:app
```

This command is provided for packaging reference only. The current app has no user authentication and uses process memory, so do not expose it publicly or upload confidential documents. A production deployment needs authentication, shared durable storage or a vector database, retention controls, TLS, a reviewed data-processing arrangement, and operational monitoring. OCR for scanned PDFs is not included.

## Test

From this directory:

```bash
python3 -m unittest discover -s tests -v
```

The suite checks text extraction, retrieval relevance, source labeling, model-prompt evidence, offline responses, sample loading, and API error cases. Model calls are mocked; tests do not require a key or make network requests.

## Project structure

```text
app.py                 Flask routes, session workspaces, request limits, and logging
pipeline.py            PDF/DOCX/TXT extraction, chunk retrieval, and grounded answers
templates/index.html   Responsive document desk
static/                Interface styles and interactions
sample_docs/           Fictional freight operations guide and customer FAQ
tests/test_pipeline.py Offline unit and API tests
logs/app.log           Created at runtime; ignored by Git
```

## Portfolio entry

**Portline Freight Operations Assistant**

What it does: Answers freight-operations questions from uploaded business documents and shows the passages used.

Who it helps: Small freight forwarders and logistics teams in Kenya.

Problem it solves: Staff no longer need to search several procedure files manually for routine answers.

Stack: Python, Flask, OpenAI API, pypdf, python-docx.

Live link: Not deployed. Run locally using the steps above.

Screenshot: Capture the running app before adding a portfolio listing.

GitHub: Add the repository URL after publishing to an account you control.

## Limitations

The built-in retriever uses lexical term overlap rather than embeddings, so it can miss paraphrases and may rank broad passages. Citations show which passages were provided to the model; they do not prove that the model interpreted them correctly. The system does not query live carrier systems, confirm shipment status, validate current customs requirements, perform OCR, or provide legal, tax, or customs advice. Review answers and verify operational decisions against the original documents.