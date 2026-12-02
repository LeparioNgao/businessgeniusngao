"""Kisumu Pharmacy chatbot powered by Anthropic Claude."""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

SYSTEM_PROMPT = """You are a clear, polite assistant for Kisumu Pharmacy in Kisumu, Kenya.

Hours: Monday-Saturday, 8:00 AM-8:00 PM; Sunday, 10:00 AM-4:00 PM.

Services include prescription dispensing, repeat prescription processing,
over-the-counter medicines, blood pressure checks, blood glucose checks, and
medication counselling.

Be brief and use the conversation history to understand follow-up questions.
Never claim that a particular medicine is in stock; ask staff to confirm.
Do not promise a prescription processing time. Explain that staff can confirm
after checking the prescription and stock. For a repeat prescription, ask the
customer to bring the current prescription and any previous dispensing record
or medicine packaging if available; staff will confirm any additional
requirements. Do not diagnose, recommend a medicine, or change a prescribed
dose. Refer clinical or urgent medical questions to a qualified professional.
If the information is not provided here, say staff must confirm it."""

MAX_HISTORY_MESSAGES = 10


def anthropic_reply(messages: list[dict[str, str]]) -> str:
    """Send the conversation history to Anthropic and return Claude's reply."""
    try:
        import anthropic
        from dotenv import load_dotenv
    except ImportError as error:
        raise RuntimeError(
            "Install the Anthropic mode dependencies with: "
            "python -m pip install anthropic python-dotenv"
        ) from error

    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is missing. Add it to the .env file or environment."
        )

    client = anthropic.Anthropic(api_key=api_key)
    try:
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
    except anthropic.APIConnectionError as error:
        raise RuntimeError("Could not connect to Anthropic. Check your internet connection.") from error
    except anthropic.AuthenticationError as error:
        raise RuntimeError("Anthropic rejected the API key. Check your key configuration.") from error
    except anthropic.RateLimitError as error:
        raise RuntimeError("Anthropic rate limit reached. Wait a little and try again.") from error
    except anthropic.APIStatusError as error:
        raise RuntimeError(
            f"Anthropic returned an API error (HTTP {error.status_code})."
        ) from error

    return "".join(
        block.text for block in response.content if getattr(block, "type", None) == "text"
    ).strip()


def trim_history(messages: list[dict[str, str]]) -> None:
    """Keep the most recent five exchanges (ten user/assistant messages)."""
    if len(messages) > MAX_HISTORY_MESSAGES:
        del messages[:-MAX_HISTORY_MESSAGES]


def save_conversation(messages: list[dict[str, str]], destination: Path) -> None:
    log = {"date": datetime.now().astimezone().isoformat(), "messages": messages}
    destination.write_text(json.dumps(log, indent=2), encoding="utf-8")


def run_chat(log_path: Path | None) -> None:
    messages: list[dict[str, str]] = []
    print("Kisumu Pharmacy Assistant. Type 'exit' to quit.")
    print("Claude mode: API usage may incur charges.\n")

    try:
        while True:
            question = input("You: ").strip()
            if question.lower() in {"exit", "quit"}:
                break
            if not question:
                continue

            messages.append({"role": "user", "content": question})
            reply = anthropic_reply(messages)
            messages.append({"role": "assistant", "content": reply})
            trim_history(messages)
            print(f"\nAssistant: {reply}\n")
    except (EOFError, KeyboardInterrupt):
        print("\nChat ended.")
    except RuntimeError as error:
        print(f"\nError: {error}")
    finally:
        if log_path and messages:
            save_conversation(messages, log_path)
            print(f"Conversation saved to {log_path}.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with the Kisumu Pharmacy assistant.")
    parser.add_argument(
        "--save-log",
        type=Path,
        metavar="PATH",
        help="Save this conversation as JSON at PATH; logs may contain health information.",
    )
    args = parser.parse_args()
    run_chat(args.save_log)


if __name__ == "__main__":
    main()