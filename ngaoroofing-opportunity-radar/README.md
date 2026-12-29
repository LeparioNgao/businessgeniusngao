# Ngao Roofing Opportunity & Content Radar

A local Python tool for collecting approved public roofing-opportunity listings and comparing them with manually recorded content engagement and sales outcomes. The first version writes to CSV so Ngao can inspect and export the records without a hosted service.

## Requirements

- Python 3.10 or newer
- The packages in `requirements.txt`

Install dependencies from this folder:

```bash
python3 -m pip install -r requirements.txt
```

## Quick start

The included source list is intentionally empty. Add a public page only after checking its terms, robots.txt, and permission for automated access. A source entry names the exact host and the CSS selectors for listing cards and their public fields:

```json
[
  {
    "name": "Approved public projects page",
    "url": "https://public.example.ke/projects",
    "allowed_host": "public.example.ke",
    "signal_type": "opportunity",
    "topic": "Commercial roofing",
    "selectors": {
      "item": "article.project",
      "title": "h2",
      "link": "a.details",
      "location": ".location",
      "date": "time"
    }
  }
]
```

Selectors vary by site; the example is a template, not a live source recommendation. Then run:

```bash
python3 radar.py scrape --sources sources.json --data signals.csv
```

To verify the scraper against the lesson's dedicated practice site, use its separate config and keep the output out of the production CSV:

```bash
python3 radar.py scrape --sources practice_sources.json --data /tmp/ngaoroofing-radar-practice.csv
```

This practice run extracts book titles and links; it is only a parser demonstration, not roofing-market research.

Add a content post after publishing it and keep its signal ID for later updates:

```bash
python3 radar.py add --type content --title "Three signs your roof needs attention" --topic "Roof maintenance" --source "Facebook" --published-at 2026-12-29
```

Record post metrics, a lead outcome, or both. Omit metrics that are not available yet:

```bash
python3 radar.py feedback --id SIGNAL_ID --status PUBLISHED --views 620 --likes 42 --comments 8 --shares 5 --inquiries 3
```

For a scraped opportunity, update its status and sales milestones as Ngao follows up:

```bash
python3 radar.py feedback --id SIGNAL_ID --status WON --qualified-leads 1 --quotes 1 --won-sales 1 --revenue-kes 85000
```

Generate a Markdown summary from the current CSV:

```bash
python3 radar.py report --data signals.csv --output weekly-report.md
```

The report ranks content topics by observed engagement rate and shows the inquiries, qualified leads, quotes, wins, and revenue manually attributed to those posts. Opportunity topics are ranked by won sales, qualified leads, and quotes. It summarizes all rows in the selected CSV; it does not yet filter by date. `sample_signals.csv` contains fictional records for an offline report preview:

```bash
python3 radar.py report --data sample_signals.csv
```

## Feedback loop

1. Review scraped opportunities and enter only relevant prospects in Ngao's lead tracker after human verification.
2. Add each published post and record its available views, likes, comments, shares, and inquiries.
3. Update opportunity rows with qualified leads, quotes, wins, and revenue when known.
4. Compare the report over consistent periods before changing which topics or sources receive attention.

The report is descriptive. Likes are not sales, and a matching topic does not prove that the post or scraped source caused a sale. The team should compare enough posts and opportunities to avoid reacting to one unusually strong result.

## Source and data safeguards

- Only HTTPS sources with an exact configured host are accepted; links to other hosts are ignored, and redirects away from the configured host are reported.
- The scraper extracts only configured title, link, location, and date fields. It does not collect names, emails, phone numbers, or personal profiles.
- Check the source's terms, robots.txt, licensing, and any API or client permission before adding it. Prefer an official API, feed, or export when available. Stop if access is disallowed.
- Requests have a timeout and a one-second default pause between sources. This initial version fetches one configured page per source, without pagination or scheduled runs.
- Social metrics and sales outcomes are entered by an authorized user; the tool does not scrape social platforms or customer records.
- Keep `signals.csv` in an access-controlled location and retain only the data Ngao needs.

## Tests

```bash
python3 -m unittest test_radar.py
```

## Current limits

This is a local MVP, not a hosted service. It has no scheduled scraping, source-specific pagination, automatic lead creation, social-platform integration, or causal attribution. Source selectors need to be reviewed when a permitted website changes its layout.