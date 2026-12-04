# Property Inquiry Extractor — Client Cycle

## Stage 1: Brief Analysis

**Problem:** A Nairobi property agent receives WhatsApp inquiries in free text and manually transfers property requirements into a spreadsheet.

**Deliverable:** A Python tool that reads one inquiry and returns consistent structured JSON for property type, bedrooms, location, budget, and rental or sale intent.

**Success criteria:** Valid JSON, missing details represented by `null`, no manual reformatting of common inquiries, and predictable handling of ambiguous text.

**Reasonable assumptions:**
- The agent provides individual WhatsApp-style text messages.
- Anthropic API credentials are supplied securely.
- The first version does not write directly to a spreadsheet or CRM.
- Extracted results require agent review before listing or quotation actions.

## Stage 2: Clarifying Question

> Which output fields and spreadsheet columns are essential for the first version? If you confirm the existing column names, I can make the JSON match them exactly.

## Stage 3: Proposal

Hello,

You need a faster way to turn informal WhatsApp property inquiries into structured enquiry records for your Nairobi listings team. I will build a Python prompt-powered extractor that accepts a customer's message and returns a consistent JSON object containing property type, bedrooms, location, budget, and rental or sale intent. Missing or unclear details will be returned safely as `null` rather than guessed.

**Deliverables:** Working Python script, structured JSON schema, built-in examples, setup instructions, and automated tests.

**Fee and timeline:** KES 12,000, delivery within 3 working days after approval and API access. Payment: 50% deposit before work begins and 50% after delivery confirmation.

The first version will not write to a spreadsheet or connect to a CRM. Shall I proceed?

## Stage 4: Scope

**Included:** Structured extraction, few-shot prompting, missing-value handling, setup documentation, and tests using simulated and representative inquiries.

**Not included:** CRM integration, spreadsheet automation, WhatsApp account setup, bulk migration, lead scoring, or guaranteed location and property validation.

**Client provides:** Anthropic API access, the agreed field names, and representative confidential-safe inquiries for acceptance testing.

## Stage 5: Build and Validation

- Added strict JSON extraction instructions.
- Tested complete, partial, and ambiguous inquiries.
- Used mocked tests so validation does not depend on live API calls.
- Confirmed missing values are not invented.

## Stage 6: Delivery Message

Hello,

The Property Inquiry Extractor is ready for review. It converts an informal inquiry into five agreed structured fields and uses `null` for missing or unclear details.

Please test the included complete, partial, and ambiguous examples. The delivery folder contains setup instructions and automated tests. Confirm once the output format matches your listing workflow.

## Stage 7: Revision Response

Spreadsheet writing would be a new feature, not a bug fix, because direct CRM or spreadsheet output was excluded from the initial scope. I can provide a separate quote after confirming the target sheet or system and column format.
