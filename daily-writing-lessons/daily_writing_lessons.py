import argparse
import csv
import json
import logging
import os
import smtplib
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from html import escape
from pathlib import Path
from urllib.parse import urlparse

import feedparser
import pytz
import requests
import schedule
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent
SOURCES_FILE = PROJECT_DIR / "rss_sources.csv"
STATE_FILE = PROJECT_DIR / "sent_lessons.json"
LOG_FILE = PROJECT_DIR / "run_log.txt"
NAIROBI = pytz.timezone("Africa/Nairobi")
load_dotenv(PROJECT_DIR / ".env")
logging.basicConfig(filename=LOG_FILE, level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(message)s")


def load_sources(path=SOURCES_FILE):
    with path.open(newline="", encoding="utf-8") as source_file:
        sources = list(csv.DictReader(source_file))
    if not sources:
        raise ValueError("Add at least one source and RSS feed URL to rss_sources.csv.")
    for source in sources:
        parsed = urlparse(source["feed_url"])
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(f"RSS feed must use HTTPS: {source['feed_url']}")
    return sources


def fetch_lessons(sources=None):
    lessons = []
    errors = []
    for source in sources or load_sources():
        try:
            response = requests.get(source["feed_url"], timeout=15,
                                    headers={"User-Agent": "DailyWritingLessons/1.0"})
            response.raise_for_status()
            feed = feedparser.parse(response.content)
            if feed.bozo and not feed.entries:
                raise ValueError("Feed could not be parsed.")
            feed_host = urlparse(source["feed_url"]).hostname
            for entry in feed.entries:
                link = entry.get("link", "")
                if (urlparse(link).scheme != "https"
                        or urlparse(link).hostname != feed_host):
                    continue
                lessons.append({
                    "source": source["source"],
                    "title": entry.get("title", "Untitled writing lesson").strip(),
                    "url": link,
                    "published": entry.get("published", "Date not provided"),
                    "published_timestamp": time.mktime(entry.published_parsed)
                    if entry.get("published_parsed") else 0,
                })
        except (requests.RequestException, ValueError, AttributeError) as error:
            errors.append(f"{source['source']}: {error}")
            logging.warning("Feed unavailable: %s", errors[-1])
    if not lessons:
        detail = "; ".join(errors) or "No valid writing lessons were found in the feeds."
        raise RuntimeError(detail)
    return sorted(lessons, key=lambda lesson: lesson["published_timestamp"], reverse=True)


def read_state(path=STATE_FILE):
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("sent_urls", [])
    except (json.JSONDecodeError, AttributeError):
        logging.warning("Ignoring invalid sent-lesson history at %s", path)
        return []


def choose_lesson(lessons, sent_urls):
    if not lessons:
        raise ValueError("No lessons are available to send.")
    sent = set(sent_urls)
    lesson = next((item for item in lessons if item["url"] not in sent), None)
    if lesson is None:
        lesson = lessons[0]
        sent = set()
    return lesson, sorted(sent | {lesson["url"]})


def save_state(sent_urls, path=STATE_FILE):
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(json.dumps({"sent_urls": sent_urls}, indent=2), encoding="utf-8")
    temporary_path.replace(path)


def build_message(lesson, recipient, sender):
    title = escape(lesson["title"])
    source = escape(lesson["source"])
    url = escape(lesson["url"], quote=True)
    date_label = escape(lesson["published"])
    practice = (
        "Read the linked lesson, then spend 10 minutes applying one idea from it "
        "to a paragraph of your own. Revise one sentence for clarity."
    )
    plain_body = (
        f"Today's writing lesson: {lesson['title']}\n"
        f"Source: {lesson['source']} ({lesson['published']})\n"
        f"Read the lesson: {lesson['url']}\n\n"
        f"Practice: {practice}"
    )
    html_body = (
        "<html><body><h2>Your writing lesson</h2>"
        f"<p><a href=\"{url}\">{title}</a></p>"
        f"<p>Source: {source} | Published: {date_label}</p>"
        f"<h3>10-minute practice</h3><p>{escape(practice)}</p>"
        "</body></html>"
    )
    message = MIMEMultipart("alternative")
    message["Subject"] = f"Your writing lesson: {lesson['title']}"
    message["From"] = sender
    message["To"] = recipient
    message.attach(MIMEText(plain_body, "plain", "utf-8"))
    message.attach(MIMEText(html_body, "html", "utf-8"))
    return message


def send_lesson(lesson, recipient=None):
    sender = os.getenv("GMAIL_ADDRESS")
    app_password = os.getenv("GMAIL_APP_PASSWORD")
    recipient = recipient or os.getenv("WRITING_LESSONS_RECIPIENT")
    if not sender or not app_password or not recipient:
        raise ValueError("Set GMAIL_ADDRESS, GMAIL_APP_PASSWORD, and WRITING_LESSONS_RECIPIENT in .env.")
    message = build_message(lesson, recipient, sender)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
        server.login(sender, app_password)
        refused = server.send_message(message)
        if refused:
            raise smtplib.SMTPRecipientsRefused(refused)


def deliver_lesson(lessons=None, state_path=STATE_FILE, recipient=None):
    entries_processed = 0
    try:
        lessons = lessons if lessons is not None else fetch_lessons()
        entries_processed = len(lessons)
        lesson, next_state = choose_lesson(lessons, read_state(state_path))
        send_lesson(lesson, recipient)
        save_state(next_state, state_path)
    except Exception as error:
        logging.error("status=error feed_entries_processed=%d error=%s", entries_processed, error)
        raise
    logging.info("status=success feed_entries_processed=%d source=%s url=%s",
                 entries_processed, lesson["source"], lesson["url"])
    return lesson


def scheduled_delivery():
    try:
        deliver_lesson()
    except Exception:
        logging.exception("Writing lesson delivery failed")


def preview(lessons=None, state_path=STATE_FILE):
    lessons = lessons if lessons is not None else fetch_lessons()
    lesson, _ = choose_lesson(lessons, read_state(state_path))
    print(f"{lesson['title']}\nSource: {lesson['source']}\nPublished: {lesson['published']}\n{lesson['url']}")
    print("\nPractice: Read the linked lesson, then spend 10 minutes applying one idea to your own paragraph.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Email a daily writing lesson from public RSS feeds.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="Show the next lesson without sending or recording it.")
    mode.add_argument("--send-now", action="store_true", help="Send one lesson now.")
    parser.add_argument("--to", help="Recipient override for --send-now.")
    parser.add_argument("--env-file", type=Path, default=PROJECT_DIR / ".env")
    parser.add_argument("--time", help="Daily delivery time, HH:MM (default: 18:00).")
    args = parser.parse_args(argv)
    load_dotenv(args.env_file, override=True)
    send_time = args.time or os.getenv("SEND_TIME", "18:00")

    if args.preview:
        preview()
    elif args.send_now:
        lesson = deliver_lesson(recipient=args.to)
        print(f"SMTP accepted: {lesson['title']}")
    else:
        schedule.every().day.at(send_time, NAIROBI).do(scheduled_delivery)
        logging.info("status=started schedule=%s timezone=Africa/Nairobi", send_time)
        print(f"Daily writing lesson scheduled for {send_time} Africa/Nairobi time. Keep this process running.")
        while True:
            schedule.run_pending()
            time.sleep(30)


if __name__ == "__main__":
    main()