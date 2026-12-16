import argparse
import csv
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://quotes.toscrape.com"
FIELDNAMES = ["quote_text", "author", "tags", "author_url"]


def fetch_page(url: str, session: requests.Session, retries: int = 3, timeout: int = 10):
    """Fetch a page with retries and clear failure handling."""
    for attempt in range(1, retries + 1):
        try:
            response = session.get(url, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.RequestException as exc:
            if attempt == retries:
                print(f"Failed to fetch {url}: {exc}")
                return None
            print(f"Attempt {attempt} failed: {exc}. Retrying...")
            time.sleep(2)


def parse_listing_cards(html: str, base_url: str) -> list[dict[str, str]]:
    """Parse four fields from each practice listing card."""
    soup = BeautifulSoup(html, "html.parser")
    listings = []

    for card in soup.select("div.quote"):
        quote_text = card.select_one("span.text")
        author = card.select_one("small.author")
        author_link = card.select_one("a[href*='/author/']")
        tag_links = card.select("div.tags a.tag")

        if not quote_text or not author:
            continue

        listings.append(
            {
                "quote_text": quote_text.get_text(" ", strip=True).strip("“”\""),
                "author": author.get_text(" ", strip=True),
                "tags": "|".join(tag.get_text(strip=True) for tag in tag_links),
                "author_url": urljoin(base_url, author_link["href"])
                if author_link and author_link.has_attr("href")
                else "",
            }
        )

    return listings


def scrape(max_pages: int = 10, delay: float = 1.0) -> list[dict[str, str]]:
    """Scrape practice listings from Quotes to Scrape, one page at a time."""
    all_listings = []
    current_url = BASE_URL

    with requests.Session() as session:
        session.headers.update({"User-Agent": "HR-Market-Monitor/1.0"})

        for page_number in range(1, max_pages + 1):
            print(f"Fetching page {page_number}: {current_url}")
            response = fetch_page(current_url, session)
            if response is None:
                break

            listings = parse_listing_cards(response.text, BASE_URL)
            all_listings.extend(listings)

            soup = BeautifulSoup(response.text, "html.parser")
            next_link = soup.select_one("li.next a")
            if not next_link:
                break

            current_url = urljoin(BASE_URL, next_link["href"])
            if page_number < max_pages:
                time.sleep(delay)

    return all_listings


def save_csv(listings: list[dict[str, str]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(listings)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape a public practice listing site.")
    parser.add_argument("--pages", type=int, default=10, help="Maximum pages to scrape")
    parser.add_argument("--delay", type=float, default=1.0, help="Delay between requests")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "scraped_listings.csv")
    args = parser.parse_args()

    if args.pages < 1:
        parser.error("--pages must be at least 1")
    if args.delay < 0:
        parser.error("--delay cannot be negative")

    listings = scrape(max_pages=args.pages, delay=args.delay)
    if not listings:
        raise SystemExit("No listings were extracted. No CSV was created.")

    save_csv(listings, args.output)
    print(f"Saved {len(listings)} listings to {args.output}")


if __name__ == "__main__":
    main()
