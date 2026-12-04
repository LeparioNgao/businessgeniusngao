# Harvey Home Depot / Ngao Quotation App — Client Cycle

## Stage 1: Brief Analysis

**Problem:** Harvey Home Depot needs an accurate, presentable quotation for Ngao roofing materials that can be edited and converted to PDF.

**Deliverable:** A browser quotation builder matching the supplied document layout, exact quantities, prices, customer details, and VAT-inclusive total.

**Success criteria:** Exact quotation line items, automatic calculations, editable quantities and recipient details, A4 print layout, and no calculation or layout errors.

**Reasonable assumptions:**
- The supplied sample is the approved visual reference.
- Prices are VAT-inclusive.
- The first version is a local browser application.
- Customer and recipient records do not require a database.

## Stage 2: Clarifying Question

> Should the first version save quotations locally or only prepare a document for printing and PDF export?

Assuming no reply, the first version will generate an A4 preview and use browser Print / Save as PDF. Quotation history and digital signatures are separate features.

## Stage 3: Proposal

Hello,

You need a clear quotation tool that reproduces the approved Harvey Home Depot format and removes manual calculation errors when preparing Ngao roofing quotations.

I will build a responsive browser app with editable quantities, automatic line totals, customer details, date settings, A4 preview, and print / PDF export. The supplied Ngao quantities and rates will be preloaded for accurate default quotations.

**Deliverables:** Browser interface, exact quotation layout, price configuration, print/PDF support, setup instructions, and validated totals.

**Fee and timeline:** KES 15,000, delivery within 4 working days. Payment: 50% deposit and 50% after delivery confirmation.

The first version will not add cloud storage, quotation history, or customer accounts. Shall I proceed?

## Stage 4: Scope

**Included:** Responsive quotation interface, exact default line items, live totals, recipient/date fields, A4 print layout, and print/save PDF support.

**Not included:** PDF downloads generated on a server, database storage, email sending, payment collection, customer accounts, digital signatures, or multi-user cloud access.

**Client provides:** Final approved prices, quantities, branding assets, contact details, and written approval of the layout.

## Stage 5: Build and Validation

- Added all supplied quotation items and prices.
- Matched recipient, date, category, table, total, and footer areas to the approved visual.
- Validated the reference total at KES 925,100.00.
- Kept connected Python quotation tools inside the project folder.

## Stage 6: Delivery Message

Hello,

The Harvey Home Depot / Ngao quotation app is ready for acceptance review. The supplied quantities and VAT-inclusive prices are loaded by default, and the preview can be edited and printed or saved as PDF.

Please verify that prices, branding, contact information, and the sample recipient/date match the approved document. The README and project folder contain setup and usage instructions.

## Stage 7: Revision Response

Quotation history, cloud storage, email delivery, and digital signatures are new features outside the original local-print scope. I can quote them separately after confirming storage, hosting, access-control, and PDF requirements.
