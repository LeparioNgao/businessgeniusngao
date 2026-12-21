import argparse
import os
import re
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

MAX_CHUNK_CHARS = 3500
MAX_CONTEXT_CHARS = 14000


def extract_pdf_text(pdf_path: Path) -> tuple[str, int]:
    """Extract text from a PDF and return (text, page count)."""
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if not pdf_path.is_file():
        raise ValueError(f"Not a file: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Please provide a file with a .pdf extension.")

    try:
        reader = PdfReader(str(pdf_path))
    except Exception as error:
        raise RuntimeError(f"Could not open the PDF: {error}") from error

    if reader.is_encrypted:
        raise RuntimeError("The PDF is encrypted. Provide an unlocked copy.")

    page_text = []
    for page_number, page in enumerate(reader.pages, start=1):
        try:
            extracted = page.extract_text() or ""
        except Exception as error:
            raise RuntimeError(
                f"Could not extract text from page {page_number}: {error}"
            ) from error
        if extracted.strip():
            page_text.append(extracted.strip())

    text = "\n\n".join(page_text)
    if not text.strip():
        raise RuntimeError(
            "No selectable text was found. This PDF may be scanned; OCR is required."
        )

    return text, len(reader.pages)


def split_text(text: str, chunk_size: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split text into overlapping chunks while preserving paragraph boundaries."""
    paragraphs = re.split(r"\n\s*\n", text)
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        if len(current) + len(paragraph) + 2 <= chunk_size:
            current = f"{current}\n\n{paragraph}".strip()
            continue

        if current:
            chunks.append(current)

        if len(paragraph) <= chunk_size:
            current = paragraph
        else:
            for start in range(0, len(paragraph), chunk_size):
                chunks.append(paragraph[start : start + chunk_size])
            current = ""

    if current:
        chunks.append(current)

    return chunks


def select_relevant_chunks(chunks: list[str], question: str) -> list[str]:
    """Rank chunks by question terms, retaining enough context for a useful answer."""
    question_terms = {
        term.lower()
        for term in re.findall(r"[a-z0-9]+", question.lower())
        if len(term) > 2
    }

    ranked: list[tuple[int, int, str]] = []
    for index, chunk in enumerate(chunks):
        lower_chunk = chunk.lower()
        score = sum(lower_chunk.count(term) for term in question_terms)
        ranked.append((score, -index, chunk))

    ranked.sort(reverse=True, key=lambda item: (item[0], item[1]))

    selected: list[str] = []
    total_chars = 0
    for score, negative_index, chunk in ranked:
        if total_chars + len(chunk) > MAX_CONTEXT_CHARS:
            continue
        selected.append(chunk)
        total_chars += len(chunk)

        if len(selected) >= 8:
            break

    if not selected:
        selected = chunks[:4]

    return selected


def answer_question(chunks: list[str], question: str) -> str:
    """Ask Anthropic a grounded question using relevant PDF text only."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is missing. Add it to the .env file."
        )

    context = "\n\n--- DOCUMENT SECTION ---\n\n".join(
        select_relevant_chunks(chunks, question)
    )

    system_prompt = (
        "You answer questions using only the provided PDF text. "
        "If the answer is not supported by the text, say that clearly. "
        "Quote short supporting phrases where useful, and do not invent facts."
    )

    client = anthropic.Anthropic(api_key=api_key)
    try:
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=700,
            system=system_prompt,
            messages=[{
                "role": "user",
                "content": (
                    f"Question: {question}\n\n"
                    f"PDF text:\n{context}"
                ),
            }],
        )
    except anthropic.APIConnectionError:
        raise RuntimeError("No internet connection. Check your connection and try again.")
    except anthropic.AuthenticationError:
        raise RuntimeError("The API key is wrong or expired. Check ANTHROPIC_API_KEY.")
    except anthropic.RateLimitError:
        raise RuntimeError("The API is busy due to rate limits. Wait and try again.")
    except anthropic.BadRequestError as error:
        if "credit balance" in str(error).lower():
            raise RuntimeError("The Anthropic account has no available API credits.")
        raise RuntimeError(f"The AI service could not process the request: {error}")

    if not response.content:
        raise RuntimeError("The AI service returned an empty response.")

    return response.content[0].text.strip()


def resolve_pdf_path(raw_path: str | None) -> Path:
    if raw_path:
        return Path(raw_path).expanduser().resolve()

    while True:
        entered = input("Enter the path to a PDF: ").strip()
        if entered:
            return Path(entered).expanduser().resolve()
        print("Please enter a PDF path.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Answer questions from text extracted from a PDF document."
    )
    parser.add_argument("pdf", nargs="?", help="Path to the PDF document")
    parser.add_argument("question", nargs="*", help="Question for the document")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    try:
        pdf_path = resolve_pdf_path(args.pdf)
        text, page_count = extract_pdf_text(pdf_path)
        chunks = split_text(text)
        print(f"Loaded: {pdf_path.name} ({page_count} pages, {len(text):,} characters)")

        questions = [" ".join(args.question).strip()] if args.question else []

        if questions:
            print(f"\nQuestion: {questions[0]}")
            print(f"Answer: {answer_question(chunks, questions[0])}")
            return 0

        print("Ask questions about the PDF. Enter 'quit' to exit.")
        while True:
            question = input("\nQuestion: ").strip()
            if question.lower() in {"quit", "exit", "q"}:
                print("Goodbye.")
                return 0
            if not question:
                continue

            print(f"Answer: {answer_question(chunks, question)}")

    except (FileNotFoundError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())