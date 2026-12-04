# Harvey Home Depot / Ngao Roofing Quotation App

A complete quotation project matching the supplied Harvey Home Depot document and Ngao roofing prices.

## Structure

- `index.html`, `styles.css`, `app.js` — browser quotation interface
- `python/roofing_quotation_app.py` — Python itemized quotation calculator
- `python/roofing_quotation_itemized.py` — interactive itemized Python quotation
- `python/callingthengaoroofingcsv.py` — manual quotation entry
- `python/ngaoroofing.py` — Ngao Roofing job tracker
- `python/roofing_materials.csv` — shared quotation materials and prices

## Features

- Harvey Home Depot Ltd. document layout
- ATT. Ann Njao and 26/11/2026 defaults
- Exact Ngao quantities and VAT-inclusive prices
- Live quantity editing and automatic totals
- A4-style print preview
- Print / Save PDF support

## Run

Open `index.html` directly in a browser, or start a local server:

```bash
cd "Ngao-Roofing-Quotation"
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Run a Python quotation

```bash
cd "Ngao-Roofing-Quotation/python"
python3 roofing_quotation_app.py
```
