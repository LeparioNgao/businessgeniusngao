import json
import os
import sys

import anthropic
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are a property inquiry extractor for a Nairobi real estate agent.

Extract the inquiry details and return ONLY valid JSON.
Use exactly these keys:
{
  "property_type": "house, apartment, bedsitter, or another specific type, or null",
  "bedrooms": "integer or null",
  "location": "location string or null",
  "budget_kes": "integer monthly or purchase budget in Kenyan shillings, or null",
  "rental_or_sale": "rental or sale or null"
}

Examples:
Inquiry: "I am looking for a 3-bedroom house in Kileleshwa, budget around 80k per month"
Answer: {"property_type":"house","bedrooms":3,"location":"Kileleshwa","budget_kes":80000,"rental_or_sale":"rental"}

Inquiry: "Do you have any bedsitters near Westlands under 20k?"
Answer: {"property_type":"bedsitter","bedrooms":1,"location":"Westlands","budget_kes":20000,"rental_or_sale":"rental"}

Rules:
- Infer that a monthly or per-month budget means rental, and a house/apartment sale inquiry means sale.
- When information is missing or ambiguous, use null.
- Convert budgets such as 80k, 80,000, or 20k to integers.
- Do not add explanations or markdown fences.
"""

TEST_INQUIRIES = [
    "I am looking for a 3-bedroom house in Kileleshwa, budget around 80k per month",
    "Do you have any bedsitters near Westlands under 20k?",
    "I want to buy a 2-bedroom apartment",
]


def extract_inquiry(raw_inquiry: str) -> dict:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is missing. Add it to the .env file.")

    client = anthropic.Anthropic(api_key=api_key)

    try:
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": raw_inquiry}],
        )
    except anthropic.APIConnectionError:
        raise RuntimeError("No internet connection. Please check your connection and try again.")
    except anthropic.AuthenticationError:
        raise RuntimeError("The API key is wrong or expired. Check ANTHROPIC_API_KEY.")
    except anthropic.RateLimitError:
        raise RuntimeError("The API is busy due to rate limits. Wait and try again.")
    except anthropic.BadRequestError as error:
        if "credit balance" in str(error).lower():
            raise RuntimeError("The Anthropic account has no available API credits. Add credits or upgrade the plan.")
        raise RuntimeError(f"The AI service could not process the inquiry: {error}")

    raw_json = response.content[0].text.strip()
    if raw_json.startswith("```"):
        raw_json = raw_json.strip("`").strip()
        if raw_json.lower().startswith("json"):
            raw_json = raw_json[4:].strip()

    try:
        extracted = json.loads(raw_json)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"The model did not return valid JSON: {raw_json}") from error

    required_fields = {
        "property_type",
        "bedrooms",
        "location",
        "budget_kes",
        "rental_or_sale",
    }
    missing = required_fields - extracted.keys()
    if missing:
        raise RuntimeError(f"The model response omitted fields: {sorted(missing)}")

    return extracted


def print_inquiry(raw_inquiry: str) -> dict:
    print(f"\nInquiry: {raw_inquiry}")
    extracted = extract_inquiry(raw_inquiry)
    print("Extracted details:")
    for field in (
        "property_type",
        "bedrooms",
        "location",
        "budget_kes",
        "rental_or_sale",
    ):
        print(f"  {field}: {extracted[field]}")
    return extracted


def main() -> None:
    if len(sys.argv) > 1:
        raw_inquiry = " ".join(sys.argv[1:]).strip()
        if not raw_inquiry:
            print("Please enter a property inquiry.")
            return
        inquiries = [raw_inquiry]
    else:
        inquiries = TEST_INQUIRIES

    try:
        for inquiry in inquiries:
            print_inquiry(inquiry)
    except RuntimeError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
