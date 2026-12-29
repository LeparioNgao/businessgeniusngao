"""Collect approved public roofing signals and summarize recorded outcomes."""

import argparse
import csv
import json
import time
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse


ROOT = Path(__file__).parent
FIELDNAMES = [
    "signal_id",
    "signal_type",
    "title",
    "topic",
    "source_name",
    "url",
    "location",
    "published_at",
    "status",
    "views",
    "likes",
    "comments",
    "shares",
    "inquiries",
    "qualified_leads",
    "quotes",
    "won_sales",
    "revenue_kes",
    "captured_at",
]
COUNT_FIELDS = (
    "views",
    "likes",
    "comments",
    "shares",
    "inquiries",
    "qualified_leads",
    "quotes",
    "won_sales",
)
VALID_TYPES = {"content", "opportunity"}
VALID_STATUSES = {
    "PLANNED",
    "PUBLISHED",
    "NEW",
    "REVIEWED",
    "CONTACTED",
    "QUALIFIED",
    "QUOTED",
    "WON",
    "LOST",
}
USER_AGENT = "NgaoRoofingOpportunityRadar/1.0 (polite public-page monitor)"


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def source_host(source: dict) -> str:
    parsed = urlparse(source.get("url", ""))
    allowed_host = source.get("allowed_host", "").lower().strip()
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Every source URL must use HTTPS.")
    if not allowed_host or parsed.hostname.lower() != allowed_host:
        raise ValueError("The source URL host must exactly match allowed_host.")
    selectors = source.get("selectors", {})
    if not all(selectors.get(name) for name in ("item", "title", "link")):
        raise ValueError("Each source needs item, title, and link CSS selectors.")
    if source.get("signal_type", "opportunity") not in VALID_TYPES:
        raise ValueError("signal_type must be content or opportunity.")
    if not source.get("name") or not source.get("topic"):
        raise ValueError("Each source needs a name and a topic.")
    return allowed_host


def load_sources(path: Path) -> list[dict]:
    try:
        sources = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read source configuration: {exc}") from exc
    if not isinstance(sources, list):
        raise ValueError("Source configuration must be a JSON list.")
    for source in sources:
        if not isinstance(source, dict):
            raise ValueError("Each source entry must be a JSON object.")
        source_host(source)
    return sources


def _text(card, selector: str) -> str:
    element = card.select_one(selector) if selector else None
    return element.get_text(" ", strip=True) if element else ""


def parse_cards(html: str, source: dict, captured_at: str | None = None) -> list[dict[str, str]]:
    """Extract configured public fields, keeping links on the approved host."""
    from bs4 import BeautifulSoup

    host = source_host(source)
    selectors = source["selectors"]
    base_url = source["url"]
    parsed_rows = []

    for card in BeautifulSoup(html, "html.parser").select(selectors["item"]):
        title = _text(card, selectors["title"])
        link_element = card.select_one(selectors["link"])
        href = link_element.get("href", "").strip() if link_element else ""
        absolute_url = urljoin(base_url, href)
        link_parts = urlparse(absolute_url)
        if not title or link_parts.scheme != "https" or link_parts.hostname != host:
            continue

        parsed_rows.append(
            {
                "signal_id": uuid.uuid4().hex[:12],
                "signal_type": source.get("signal_type", "opportunity"),
                "title": title,
                "topic": source["topic"],
                "source_name": source["name"],
                "url": absolute_url,
                "location": _text(card, selectors.get("location", "")),
                "published_at": _text(card, selectors.get("date", "")),
                "status": "NEW" if source.get("signal_type", "opportunity") == "opportunity" else "PLANNED",
                **{field: "0" for field in COUNT_FIELDS},
                "revenue_kes": "0",
                "captured_at": captured_at or now_utc(),
            }
        )
    return parsed_rows


def read_signals(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def write_signals(path: Path, signals: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(signals)


def merge_new_signals(existing: list[dict[str, str]], discovered: list[dict[str, str]]) -> int:
    known_urls = {row.get("url", "").rstrip("/") for row in existing if row.get("url")}
    added = 0
    for signal in discovered:
        url = signal.get("url", "").rstrip("/")
        if url and url in known_urls:
            continue
        existing.append(signal)
        if url:
            known_urls.add(url)
        added += 1
    return added


def scrape_sources(sources: list[dict], signals: list[dict[str, str]], delay: float = 1.0) -> tuple[int, list[str]]:
    import requests

    added = 0
    errors = []
    with requests.Session() as session:
        session.headers.update({"User-Agent": USER_AGENT})
        for index, source in enumerate(sources):
            try:
                host = source_host(source)
                response = session.get(source["url"], timeout=15)
                response.raise_for_status()
                if urlparse(response.url).hostname != host:
                    raise ValueError("Redirected away from the approved source host.")
                rows = parse_cards(response.text, source)
                added += merge_new_signals(signals, rows)
            except (requests.RequestException, ValueError) as exc:
                errors.append(f"{source.get('name', source.get('url', 'source'))}: {exc}")
            if index < len(sources) - 1:
                time.sleep(delay)
    return added, errors


def add_manual_signal(
    signals: list[dict[str, str]],
    signal_type: str,
    title: str,
    topic: str,
    source_name: str = "",
    url: str = "",
    location: str = "",
    published_at: str = "",
) -> dict[str, str]:
    if signal_type not in VALID_TYPES:
        raise ValueError("signal_type must be content or opportunity.")
    if not title.strip() or not topic.strip():
        raise ValueError("Title and topic are required.")
    signal = {
        "signal_id": uuid.uuid4().hex[:12],
        "signal_type": signal_type,
        "title": title.strip(),
        "topic": topic.strip(),
        "source_name": source_name.strip(),
        "url": url.strip(),
        "location": location.strip(),
        "published_at": published_at.strip(),
        "status": "PLANNED" if signal_type == "content" else "NEW",
        **{field: "0" for field in COUNT_FIELDS},
        "revenue_kes": "0",
        "captured_at": now_utc(),
    }
    signals.append(signal)
    return signal


def record_feedback(signals: list[dict[str, str]], signal_id: str, updates: dict[str, object]) -> None:
    signal = next((row for row in signals if row.get("signal_id") == signal_id), None)
    if signal is None:
        raise ValueError(f"No signal found with id {signal_id}.")
    for field, value in updates.items():
        if value is None:
            continue
        if field in COUNT_FIELDS:
            if value < 0:
                raise ValueError(f"{field} cannot be negative.")
            signal[field] = str(value)
        elif field == "revenue_kes":
            if value < 0:
                raise ValueError("revenue_kes cannot be negative.")
            signal[field] = f"{value:.2f}"
        elif field == "status":
            if value not in VALID_STATUSES:
                raise ValueError(f"status must be one of: {', '.join(sorted(VALID_STATUSES))}.")
            signal[field] = value


def _metric(row: dict[str, str], field: str) -> float:
    try:
        value = float(row.get(field) or 0)
    except ValueError as exc:
        raise ValueError(f"Invalid {field} value for signal {row.get('signal_id', '?')}.") from exc
    if value < 0:
        raise ValueError(f"{field} cannot be negative.")
    return value


def render_report(signals: list[dict[str, str]]) -> str:
    content = defaultdict(lambda: {
        "items": 0,
        "views": 0,
        "engagements": 0,
        "inquiries": 0,
        "qualified_leads": 0,
        "quotes": 0,
        "won_sales": 0,
        "revenue_kes": 0.0,
    })
    opportunities = defaultdict(lambda: {"items": 0, "qualified_leads": 0, "quotes": 0, "won_sales": 0, "revenue_kes": 0.0})

    for row in signals:
        topic = (row.get("topic") or "Uncategorized").strip() or "Uncategorized"
        if row.get("signal_type") == "content":
            metrics = content[topic]
            metrics["items"] += 1
            metrics["views"] += _metric(row, "views")
            metrics["engagements"] += sum(_metric(row, field) for field in ("likes", "comments", "shares"))
            for field in ("inquiries", "qualified_leads", "quotes", "won_sales", "revenue_kes"):
                metrics[field] += _metric(row, field)
        elif row.get("signal_type") == "opportunity":
            metrics = opportunities[topic]
            metrics["items"] += 1
            for field in ("qualified_leads", "quotes", "won_sales", "revenue_kes"):
                metrics[field] += _metric(row, field)

    lines = ["# Ngao Roofing Weekly Signal Report", "", f"Signals reviewed: {len(signals)}", ""]
    lines.extend(["## Content performance", "", "Engagement rate = (likes + comments + shares) / views. Metrics are manually recorded.", ""])
    if content:
        lines.extend([
            "| Topic | Posts | Views | Engagement rate | Inquiries | Qualified leads | Quotes | Won sales | Revenue (KES) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ])
        ranked_content = sorted(
            content.items(),
            key=lambda item: (
                item[1]["engagements"] / item[1]["views"] if item[1]["views"] else 0,
                item[1]["engagements"],
            ),
            reverse=True,
        )
        for topic, metrics in ranked_content:
            rate = metrics["engagements"] / metrics["views"] * 100 if metrics["views"] else 0
            lines.append(
                f"| {topic} | {metrics['items']} | {int(metrics['views'])} | {rate:.2f}% | "
                f"{int(metrics['inquiries'])} | {int(metrics['qualified_leads'])} | {int(metrics['quotes'])} | "
                f"{int(metrics['won_sales'])} | {metrics['revenue_kes']:,.2f} |"
            )
    else:
        lines.append("No content results have been recorded yet.")

    lines.extend(["", "## Opportunity outcomes", "", "| Topic | Signals | Qualified leads | Quotes | Won sales | Revenue (KES) |", "|---|---:|---:|---:|---:|---:|"])
    if opportunities:
        ranked_opportunities = sorted(
            opportunities.items(),
            key=lambda item: (item[1]["won_sales"], item[1]["qualified_leads"], item[1]["quotes"]),
            reverse=True,
        )
        for topic, metrics in ranked_opportunities:
            lines.append(
                f"| {topic} | {metrics['items']} | {int(metrics['qualified_leads'])} | "
                f"{int(metrics['quotes'])} | {int(metrics['won_sales'])} | {metrics['revenue_kes']:,.2f} |"
            )
    else:
        lines.append("No opportunity outcomes have been recorded yet.")

    lines.extend([
        "",
        "## How to read this report",
        "",
        "These are descriptive results, not proof that a post or source caused a sale. Compare like periods and review a useful sample before changing the content plan.",
        "",
    ])
    return "\n".join(lines)


def _add_feedback_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--status", choices=sorted(VALID_STATUSES))
    for field in COUNT_FIELDS:
        parser.add_argument(f"--{field.replace('_', '-')}", dest=field, type=int)
    parser.add_argument("--revenue-kes", type=float)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ngao Roofing opportunity and content signal radar")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scrape_parser = subparsers.add_parser("scrape", help="Scrape configured, approved public pages")
    scrape_parser.add_argument("--sources", type=Path, default=ROOT / "sources.json")
    scrape_parser.add_argument("--data", type=Path, default=ROOT / "signals.csv")
    scrape_parser.add_argument("--delay", type=float, default=1.0)

    add_parser = subparsers.add_parser("add", help="Add a content post or opportunity manually")
    add_parser.add_argument("--type", dest="signal_type", choices=sorted(VALID_TYPES), required=True)
    add_parser.add_argument("--title", required=True)
    add_parser.add_argument("--topic", required=True)
    add_parser.add_argument("--source", dest="source_name", default="")
    add_parser.add_argument("--url", default="")
    add_parser.add_argument("--location", default="")
    add_parser.add_argument("--published-at", default="")
    add_parser.add_argument("--data", type=Path, default=ROOT / "signals.csv")

    feedback_parser = subparsers.add_parser("feedback", help="Record engagement and sales outcomes")
    feedback_parser.add_argument("--id", dest="signal_id", required=True)
    feedback_parser.add_argument("--data", type=Path, default=ROOT / "signals.csv")
    _add_feedback_arguments(feedback_parser)

    report_parser = subparsers.add_parser("report", help="Print a performance and opportunity summary")
    report_parser.add_argument("--data", type=Path, default=ROOT / "signals.csv")
    report_parser.add_argument("--output", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "scrape":
            if args.delay < 0:
                parser.error("--delay cannot be negative")
            sources = load_sources(args.sources)
            signals = read_signals(args.data)
            added, errors = scrape_sources(sources, signals, args.delay)
            write_signals(args.data, signals)
            print(f"Added {added} new signals; {len(sources) - len(errors)} source(s) fetched successfully.")
            for error in errors:
                print(f"Source error: {error}")
        elif args.command == "add":
            signals = read_signals(args.data)
            signal = add_manual_signal(
                signals,
                args.signal_type,
                args.title,
                args.topic,
                args.source_name,
                args.url,
                args.location,
                args.published_at,
            )
            write_signals(args.data, signals)
            print(f"Added {signal['signal_type']} signal {signal['signal_id']}.")
        elif args.command == "feedback":
            signals = read_signals(args.data)
            updates = {field: getattr(args, field) for field in (*COUNT_FIELDS, "revenue_kes", "status")}
            record_feedback(signals, args.signal_id, updates)
            write_signals(args.data, signals)
            print(f"Updated signal {args.signal_id}.")
        elif args.command == "report":
            report = render_report(read_signals(args.data))
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(report, encoding="utf-8")
                print(f"Wrote report to {args.output}.")
            else:
                print(report)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())