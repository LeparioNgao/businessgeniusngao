"""Three-step AI workflow: research, summarize, format."""

import argparse
import logging
import os
import sys
from typing import Callable, Optional

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


load_dotenv() if load_dotenv else None

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
LOG_FILE = os.getenv("WORKFLOW_LOG_FILE", "automation.log")


class WorkflowError(RuntimeError):
    """An error tied to a specific pipeline step."""

    def __init__(self, step: str, topic: str, original: Exception):
        super().__init__(f"Step {step} failed for topic '{topic}': {original}")
        self.step = step
        self.topic = topic
        self.original = original


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(LOG_FILE, encoding="utf-8")],
    )


def get_client() -> Optional[object]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    if OpenAI is None:
        raise RuntimeError("The openai package is not installed")
    return OpenAI(api_key=api_key)


def complete(client: object, prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    text = response.choices[0].message.content
    if not text or not text.strip():
        raise RuntimeError("The model returned an empty response")
    return text.strip()


def research(topic: str, client: Optional[object] = None) -> str:
    """Gather fact-focused background material for a Kenyan business audience."""
    if not topic or not topic.strip():
        raise ValueError("Topic cannot be empty")
    if client is None:
        return (
            f"Offline research brief for: {topic}. "
            "Verify current facts with primary Kenyan sources before publication. "
            "Consider market size, customer demand, regulatory context, costs, competition, "
            "and practical implications for SMEs in Kenya."
        )

    prompt = (
        "Research the following topic for a Kenyan business audience. "
        "Separate confirmed facts from uncertainty, cite source names or publisher names where possible, "
        "and do not invent statistics or recent developments.\n\n"
        f"Topic: {topic}"
    )
    return complete(client, prompt)


def summarize(raw_text: str, client: Optional[object] = None) -> str:
    """Condense research into exactly five decision-ready bullet points."""
    if not raw_text or not raw_text.strip():
        raise ValueError("Research text cannot be empty")
    if client is None:
        lines = [
            "- Relevance: A business brief can clarify the topic's practical value for Kenyan SMEs.",
            "- Current context: Source-backed market and regulatory facts must be verified before use.",
            "- Customer needs: Identify the target audience and the problem it needs solved.",
            "- Commercial implications: Compare costs, adoption barriers, and likely benefits.",
            "- Recommended action: Use credible local evidence and publish only defensible conclusions.",
        ]
        return "\n".join(lines)

    prompt = (
        "Summarize the following research into exactly five concise bullet points. "
        "Use only information supported by the text. Make each point useful for business decisions.\n\n"
        f"Research:\n{raw_text}"
    )
    return complete(client, prompt)


def format_output(summary: str, client: Optional[object] = None) -> str:
    """Turn five key points into a polished two-paragraph professional brief."""
    if not summary or not summary.strip():
        raise ValueError("Summary cannot be empty")
    if client is None:
        return (
            "Executive context\n"
            "This brief outlines the most important considerations for the proposed topic, "
            "with emphasis on practical relevance for Kenyan businesses. "
            "The available points identify market needs, evidence requirements, adoption barriers, "
            "and decision-making priorities.\n\n"
            "Recommended direction\n"
            "A defensible next step is to validate the claims against current primary sources, "
            "confirm the target customer, and quantify costs and benefits before implementation. "
            "The final brief should make clear which findings are confirmed and which require further review."
        )

    prompt = (
        "Turn these points into a professional two-paragraph marketing or business brief. "
        "Use clear, formal English. Do not add unsupported facts or make commitments.\n\n"
        f"Key points:\n{summary}"
    )
    return complete(client, prompt)


def run_pipeline(topic: str, client: Optional[object] = None) -> str:
    """Run research, summarization, and formatting in sequence with step-aware errors."""
    topic = topic.strip() if topic else ""
    if not topic:
        return "Pipeline failed. Topic is required."

    logging.info("Pipeline started: topic='%s'", topic)

    steps: tuple[tuple[str, Callable[..., str], str], ...] = (
        ("research", research, topic),
        ("summarize", summarize, ""),
        ("format_output", format_output, ""),
    )

    try:
        raw = research(topic, client)
        logging.info("[2/3] Research completed")

        summary = summarize(raw, client)
        logging.info("[3/3] Summary completed")

        final = format_output(summary, client)
        logging.info("Pipeline completed OK")
        return final
    except Exception as exc:
        # The step is identified from the stage of execution.
        step = "research" if "raw" not in locals() else "summarize" if "summary" not in locals() else "format_output"
        workflow_error = WorkflowError(step, topic, exc)
        logging.error("%s", workflow_error)
        return f"Pipeline failed at {step}. Check {LOG_FILE} for details."


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a professional brief with a three-step AI workflow.")
    parser.add_argument("topic", nargs="?", default="M-Pesa payment trends among Nairobi SMEs")
    parser.add_argument("--offline", action="store_true", help="Use built-in offline fallbacks without an API key")
    return parser.parse_args()


def main() -> int:
    configure_logging()
    args = parse_args()

    try:
        client = None if args.offline else get_client()
        if client is None and not args.offline:
            logging.warning("No OPENAI_API_KEY configured; using offline fallbacks")
        print(f"[1/3] Researching: {args.topic}")
        print(run_pipeline(args.topic, client))
        return 0
    except Exception as exc:
        logging.error("Unexpected workflow error: %s", exc)
        print("Pipeline failed unexpectedly. Check the automation log for details.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
