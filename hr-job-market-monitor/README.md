# HR Job Market Monitor

## What it does
This delivery provides a respectful, paginated web scraper for a public practice target: `https://quotes.toscrape.com`. It demonstrates extraction of at least four fields per listing and CSV export without targeting private or live HR data.

The practice CSV fields are `quote_text`, `author`, `tags`, and `author_url`. In a real job-board adaptation, the same structure can represent `job_title`, `company`, `location`, `salary_range`, `job_url`, and `posted_date`.

## Requirements
- Python 3.10+
- `requests`
- `beautifulsoup4`

Install and run from this folder:

```bash
python3 -m pip install requests beautifulsoup4
python3 scrape_listings.py --pages 10 --delay 1 --output scraped_listings.csv
```

Run parser tests:

```bash
python3 -m unittest test_scrape_listings.py
```

## Adapting to a live jobs board
1. Obtain written client approval and confirm the board permits automated access through its terms, robots.txt, and API/licence.
2. Prefer an official API or provided data export. If HTML is explicitly approved, replace the selectors in `parse_listing_cards` for title, company, location, salary, URL, and date.
3. Add de-duplication, change detection, scheduled execution, field normalisation, and email or dashboard delivery.
4. Keep only job data needed for analysis. Avoid applicants, private profiles, protected attributes, and personal contact data.

## Ethical and legal checks
- Kenya Data Protection Act 2019 compliance and a lawful, documented purpose.
- Privacy notice and retention limits; data minimisation and access control.
- Website terms, robots.txt, copyright/licence, and any reasonable API rate limits.
- Security of credentials and environment variables; no credentials in source control.
- Human review for automated decisions; do not use scraped data to discriminate or score people.

## Output
The script writes `scraped_listings.csv` in UTF-8. It uses retry handling, timeouts, a user-agent, and one-second pauses by default.

## Pricing note
- **Setup fee:** KES 35,000 for source review, selector/API integration, cleaning, and a first report.
- **Monthly retainer:** KES 25,000 for one weekly run, report delivery, monitoring, and routine selector/API maintenance.
- Hosting and substantial restructuring are billed separately.
