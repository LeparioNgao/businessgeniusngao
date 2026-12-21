# PDF Document Question Answering

A Python exercise that extracts selectable text from a PDF, splits it into chunks, finds sections relevant to a question, and asks Claude to answer using only that text.

## Setup

```bash
python -m pip install -r requirements.txt
```

Set `ANTHROPIC_API_KEY` in `.env`. Never commit API keys.

## Run

Interactive mode:

```bash
python workingwithdocuments.py path/to/document.pdf
```

One-question mode:

```bash
python workingwithdocuments.py path/to/document.pdf "What are the payment terms?"
```

If the PDF path is omitted, the script asks for it. Scanned PDFs require OCR before they can be processed.

## Test

```bash
python -m unittest test_workingwithdocuments.py -v
```
