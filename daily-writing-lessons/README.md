# Daily Writing Lessons

A small scheduled email service that selects one article from public writing-advice RSS feeds and sends its title, source, link, and an original 10-minute practice prompt. It does not copy full articles or RSS article bodies.

## Setup

```bash
cd daily-writing-lessons
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set `GMAIL_ADDRESS`, a 16-character Gmail App Password without display spaces, and `WRITING_LESSONS_RECIPIENT` in `.env`. Never commit `.env`.

The feed list is editable in `rss_sources.csv`. The initial sources are Daily Writing Tips and The Write Practice. The app stores sent links in the ignored `sent_lessons.json` and cycles through available feed items before repeating one.

## Run

Preview the next lesson without sending or updating history:

```bash
python daily_writing_lessons.py --preview
```

Send one lesson now:

```bash
python daily_writing_lessons.py --send-now
```

For development, run the built-in scheduler for 6:00 PM East Africa Time:

```bash
python daily_writing_lessons.py
```

The built-in scheduler runs in the foreground and stops with the process. Keep the host awake and connected.

## Persistent Schedule

For a machine that uses East Africa Time, configure cron to call the one-shot sender daily. Replace the paths with this project's absolute paths:

```cron
0 18 * * * /absolute/path/daily-writing-lessons/.venv/bin/python /absolute/path/daily-writing-lessons/daily_writing_lessons.py --send-now
```

1. Install dependencies and create `.env` as described above.
2. Run `python daily_writing_lessons.py --preview`, then `python daily_writing_lessons.py --send-now` to verify it manually.
3. Add the cron line above; keep the host online and set its timezone to `Africa/Nairobi`.

Each delivery attempt writes one status line to `run_log.txt`, including the number of feed entries processed. Success means Gmail's SMTP server accepted the message, not that it reached the inbox. Cron is a more durable choice than leaving a terminal loop open, but the host still needs to be running.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover source rotation, email rendering, delivery history, and failure handling without sending mail.

## Commercial Estimate

Illustrative quote: **KES 15,000 one-off** for setup, source configuration, and handover. An optional **KES 2,000/month support retainer** could cover agreed maintenance; it is not required to run the app. Actual price and dates require client approval. Hosting and premium writing content are excluded.

## Limitations

- The app depends on the configured publishers' RSS feeds and current network access.
- It sends a lesson link and a short original exercise, not the publisher's article text.
- Publishers may change feeds, terms, or availability; feed failures are written to the log.
- The computer or host must be running at the scheduled time.