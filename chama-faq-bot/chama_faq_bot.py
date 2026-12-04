"""Command-line Chama FAQ bot with live OpenAI and offline demo modes."""

import argparse
import json
import os
import sys
from pathlib import Path

MAX_HISTORY_MESSAGES = 10
KNOWLEDGE_PATH = Path(__file__).with_name("knowledge_base.json")


def load_knowledge(path: Path = KNOWLEDGE_PATH) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise RuntimeError(f"Knowledge base not found: {path}") from error
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Knowledge base is not valid JSON: {path}") from error


def build_system_prompt(knowledge: dict) -> str:
    return f"""You are a polite FAQ assistant for {knowledge['chama_name']} in Kenya.
Answer briefly and only from this approved knowledge base:
- Meetings: {knowledge['meeting_schedule']}
- Contributions: {knowledge['contributions']}
- Fines: {knowledge['fines']}
- Loans: {knowledge['loans']}
- Membership: {knowledge['membership']}
- Minutes and records: {knowledge['minutes_and_records']}
- Meeting agenda: {knowledge['meeting_agenda']}

Rule: {knowledge['scope_rule']}
Never invent rules, balances, dates, or personal decisions.
Use conversation history for follow-up questions. Keep answers concise and practical."""


def openai_reply(messages: list[dict[str, str]], knowledge: dict) -> str:
    try:
        import openai
        from dotenv import load_dotenv
    except ImportError as error:
        raise RuntimeError("Install dependencies with: python -m pip install openai python-dotenv") from error

    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to the .env file or environment.")

    client = openai.OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": build_system_prompt(knowledge)}, *messages],
            timeout=30,
        )
    except openai.AuthenticationError as error:
        raise RuntimeError("OpenAI rejected the API key. Check your .env file.") from error
    except openai.RateLimitError as error:
        raise RuntimeError("API rate limit reached. Wait 60 seconds and try again.") from error
    except openai.APIConnectionError as error:
        raise RuntimeError("Could not connect to OpenAI. Check your internet connection.") from error
    except openai.APITimeoutError as error:
        raise RuntimeError("The API request timed out. Try again.") from error
    except Exception as error:
        raise RuntimeError(f"OpenAI returned an unexpected error: {error}") from error

    return (response.choices[0].message.content or "").strip()


def trim_history(messages: list[dict[str, str]]) -> None:
    if len(messages) > MAX_HISTORY_MESSAGES:
        del messages[:-MAX_HISTORY_MESSAGES]


def offline_reply(question: str, knowledge: dict) -> str:
    text = question.lower()
    if any(word in text for word in ("agenda", "minutes", "record", "treasurer", "secretary")):
        if "agenda" in text:
            return knowledge["meeting_agenda"]
        return knowledge["minutes_and_records"]
    if any(word in text for word in ("fine", "penalty", "late", "absent", "absence", "miss a meeting", "missing")):
        return knowledge["fines"]
    if any(word in text for word in ("when", "meeting", "met", "saturday")):
        return knowledge["meeting_schedule"]
    if any(word in text for word in ("contribute", "contribution", "due", "amount", "payment")):
        return knowledge["contributions"]
    if any(word in text for word in ("loan", "borrow", "guarantor", "credit")):
        return knowledge["loans"]
    if any(word in text for word in ("join", "membership", "register", "member", "registration")):
        return knowledge["membership"]
    if any(word in text for word in ("balance", "arrears", "statement", "savings")):
        return "Please ask the treasurer to confirm your personal balance or arrears."
    if any(word in text for word in ("legal", "law", "contract", "dispute")):
        return "Please ask the secretary or a qualified adviser to confirm this; I cannot decide legal or dispute matters."
    return "I do not have an approved answer for that in the knowledge base. Please ask the secretary and check the chama rules."


def run_chat(knowledge: dict, offline: bool) -> None:
    messages: list[dict[str, str]] = []
    mode = "offline demo" if offline else "live OpenAI"
    print(f"{knowledge['chama_name']} FAQ Bot — {mode}")
    print("Type 'exit' to quit.\n")

    try:
        while True:
            question = input("Member: ").strip()
            if question.lower() in {"exit", "quit"}:
                break
            if not question:
                print("Error: Enter a question before pressing Enter.")
                continue

            messages.append({"role": "user", "content": question})
            try:
                reply = offline_reply(question, knowledge) if offline else openai_reply(messages, knowledge)
            except RuntimeError as error:
                print(f"Error: {error}\n")
                messages.pop()
                continue
            if not reply:
                print("Error: No response was received. Try again.")
                messages.pop()
                continue

            messages.append({"role": "assistant", "content": reply})
            trim_history(messages)
            print(f"Assistant: {reply}\n")
    except (EOFError, KeyboardInterrupt):
        print("\nChat ended.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Answer approved Chama FAQ questions.")
    parser.add_argument("--offline", action="store_true", help="Use the local demo without API calls.")
    parser.add_argument("--question", help="Ask one question and exit.")
    args = parser.parse_args()

    try:
        knowledge = load_knowledge()
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)

    if args.question:
        question = args.question.strip()
        if not question:
            print("Error: Enter a non-empty question.", file=sys.stderr)
            raise SystemExit(1)
        try:
            reply = offline_reply(question, knowledge) if args.offline else openai_reply([{"role": "user", "content": question}], knowledge)
        except RuntimeError as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
        if not reply:
            print("Error: No response was received.", file=sys.stderr)
            raise SystemExit(1)
        print(reply)
        return

    run_chat(knowledge, args.offline)


if __name__ == "__main__":
    main()
