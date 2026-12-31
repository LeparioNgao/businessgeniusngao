Machine Learning Masterclass

A practical collection of Python exercises, API data-processing lessons, and machine learning projects developed during the Machine Learning Masterclass.

Featured Work

API Response Parsing

[`Apiresponses.py`](./Apiresponses.py)

A Python lesson demonstrating how to work with nested API responses and JSON-like data.

Topics covered:

- Navigating nested dictionaries
- Handling optional `None` values
- Filtering and transforming records
- Processing paginated responses
- Calculating weekly statistics
- Flattening nested data
- Parsing X API-style responses
- Calculating engagement rates

Run it with:

```bash
python3 Apiresponses.py
```

GitHub Portfolio Lesson

[`program/week-09/Githubportfolio`](./program/week-09/Githubportfolio)

A lesson about presenting machine learning work professionally on GitHub.

Topics covered:

- Creating a GitHub profile README
- Writing project README files
- Selecting repositories to pin
- Maintaining useful commit history
- Using branches and pull requests
- Preparing projects for employers and clients

Property Inquiry Extractor

[`property-inquiry-extractor`](./property-inquiry-extractor)

A prompt-engineering exercise that uses a structured system prompt and few-shot examples to convert Nairobi property WhatsApp inquiries into parsed Python dictionaries.

Topics covered:

- System prompts
- Few-shot examples
- Structured JSON output
- Missing and ambiguous values
- Anthropic API error handling
- Mocked automated testing

Run it with:

```bash
python3 property-inquiry-extractor/property_inquiry_extractor.py
```

Daily Sales Email Report

[`email-sales-report`](./email-sales-report)

A standalone daily retail sales report that calculates revenue, distinct transactions, top-selling item, and low-stock alerts from CSV files, then sends an HTML email through Gmail.

Run the offline preview with:

```bash
cd email-sales-report
python email_sales_report.py --preview
```

Peka Glassmart and Paints Shop Sales Desk

[`paint-glass-sales-ledger`](./paint-glass-sales-ledger)

A local-only browser app for Peka Glassmart and Paints Shop to record customer contacts, sales, payments, and outstanding balances. It includes setup instructions, a pilot scope and proposal, tests, and a shop feedback sheet.

Run it after installing its requirements:

```bash
cd paint-glass-sales-ledger
python3 -m pip install -r requirements.txt
python3 app.py
```

Open `http://127.0.0.1:5052` on the same computer. See its README before using real customer data.

Daily Writing Lessons

[`daily-writing-lessons`](./daily-writing-lessons)

A scheduled email app that selects writing advice from public RSS feeds, links to the original article, and adds a short original practice prompt.

Preview the next lesson without sending email:

```bash
cd daily-writing-lessons
python daily_writing_lessons.py --preview
```

Multistep AI Workflow

[`multistep-ai-workflow`](./multistep-ai-workflow)

A client-ready Python workflow that chains research, summarization, and professional brief formatting. It includes step-aware error logging, mocked tests, live OpenAI mode, and offline fallback mode.

Run an offline example with:

```bash
cd multistep-ai-workflow
python3 multistep_ai_workflow.py --offline "M-Pesa payment trends among Nairobi SMEs"
```

Repository Structure

```text
.
├── Apiresponses.py
├── email-sales-report/
│   ├── email_sales_report.py
│   ├── sales_records.csv
│   └── inventory.csv
├── daily-writing-lessons/
│   ├── daily_writing_lessons.py
│   └── rss_sources.csv
├── paint-glass-sales-ledger/
│   ├── app.py
│   ├── templates/
│   └── tests/
└── program/
    └── week-09/
        └── Githubportfolio
```

Additional projects will be added here after their folders, entry points, and run instructions have been verified.

Quick Start

Clone the repository:

```bash
git clone YOUR-REPOSITORY-URL
cd "MACHINE LEARNING MASTERCLASS"
```

Run the API response parsing example:

```bash
python3 Apiresponses.py
```

Technology

- Python
- JSON and API response handling
- Data transformation
- Statistical calculations
- Git and GitHub
- Machine learning concepts

Project Documentation Standard

Each completed project should include:

- A clear project README
- The problem it solves
- Setup instructions
- A run command
- Example output
- Dependencies
- Limitations and possible improvements

Progress

- [x] Python data structures
- [x] Nested API response parsing
- [x] Data filtering and transformation
- [x] Pagination concepts
- [x] API-style data analysis
- [x] GitHub portfolio planning
- [ ] Add verified machine learning projects
- [ ] Add project-specific README files
- [ ] Add tests
- [ ] Publish selected projects on GitHub

Client-Ready Project Work

All recent exercises now follow the complete client engagement format: brief analysis, clarifying question, proposal, written scope, build, delivery message, testing, and revision-response handling.

The reusable standard is documented in [`CLIENT_WORK_FORMAT.md`](./CLIENT_WORK_FORMAT.md).

- [`Property Inquiry Extractor`](./property-inquiry-extractor/CLIENT_CYCLE.md) — structured WhatsApp property inquiry extraction
- [`Peka Glassmart and Paints Shop`](./paint-glass-sales-ledger/CLIENT_CYCLE.md) — local customer sales and debt ledger; owner test pending
- [`Kisumu Pharmacy Chatbot`](./kisumu-pharmacy-chatbot/CLIENT_CYCLE.md) — contextual pharmacy FAQ assistant
- [`Kericho Tea Estate Agent`](./tea-agent/CLIENT_CYCLE.md) — weather-based harvest decision agent
- [`Harvey Home Depot / Ngao Quotation App`](./Ngao-Roofing-Quotation/CLIENT_CYCLE.md) — print-ready roofing quotation builder

Each project remains a learning deliverable, but its supporting documents present the work as a scoped, payable client project rather than an isolated classroom exercise.

Author

Filicent Lepario
