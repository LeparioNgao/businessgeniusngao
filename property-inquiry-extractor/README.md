# Property Inquiry Extractor

## Problem

A Nairobi property agent receives informal WhatsApp inquiries and currently copies key details into a spreadsheet manually. This script uses prompt engineering to extract consistent structured fields from each inquiry.

## Extracted Fields

- `property_type`: The kind of property requested, such as house, apartment, or bedsitter.
- `bedrooms`: The requested bedroom count. It matters for matching the agent's listings.
- `location`: The preferred Nairobi area or neighbourhood. It narrows the inventory search.
- `budget_kes`: The customer's budget converted to an integer in Kenyan shillings.
- `rental_or_sale`: Whether the inquiry is for a rental or a purchase. This determines the correct listing workflow.

Missing or ambiguous details are returned as `null`.

## Prompting Technique

The script sends Claude a system prompt with a clear role, exact JSON schema, few-shot examples, and missing-data rules. This makes replies predictable and parseable with `json.loads()` rather than manually interpreting free text.

## Setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install anthropic python-dotenv
```

Create a `.env` file in the repository root:

```text
ANTHROPIC_API_KEY=your_key_here
```

Never commit `.env` or your API key.

## Run

Run the built-in three test inquiries:

```bash
python3 property-inquiry-extractor/property_inquiry_extractor.py
```

Or test a custom inquiry:

```bash
python3 property-inquiry-extractor/property_inquiry_extractor.py "I need a 1-bedroom apartment in Kilimani"
```

## Test Cases

The built-in test set includes:

1. A complete 3-bedroom house rental inquiry.
2. A bedsitter inquiry with a budget and location.
3. A sale inquiry with missing budget and location, demonstrating `null` handling.

## Limitations

- The model can still misinterpret unusual phrasing or budgets.
- Results depend on the Anthropic API and account availability.
- The script should be extended with automated validation before being used in production spreadsheets.
