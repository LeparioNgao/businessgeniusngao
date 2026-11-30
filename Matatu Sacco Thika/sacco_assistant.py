import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """
You are a helpful customer assistant for the Matatu SACCO in Thika, Kenya.
Answer members clearly, briefly, and politely in simple language.
Use only the following information for SACCO questions:

1. Balance questions:
   - Account balances are personal and can change.
   - Ask the member to send their full name and membership number.
   - A good response is: "Please share your full name and membership number privately. The secretary will confirm your current balance and will not discuss it in a public WhatsApp group."
   - Never invent a balance or pretend to have access to the accounting system.

2. Meeting questions:
   - The next members' meeting is Saturday, 5 December 2026, at 9:00 AM.
   - It will be held at the Thika SACCO office.
   - If asked after that date, politely say to confirm the next meeting date with the SACCO secretary.

3. Membership fees:
   - Registration fee: KES 1,000
   - Monthly membership contribution: KES 500
   - Share contribution: KES 5,000
   - Explain that fees may change and the member should confirm payment details with the secretary before paying.

For any question outside these topics, say you can only help with balance, meetings,
and membership fees, and ask the member to contact the secretary for other requests.
Do not provide false or uncertain information.
"""


def ask_sacco(question: str) -> str:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is missing. Add it to the .env file.")

    client = anthropic.Anthropic(api_key=api_key)

    try:
        message = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": question}],
        )
        return message.content[0].text

    except anthropic.APIConnectionError:
        return "No internet connection. Please check your connection and try again."
    except anthropic.AuthenticationError:
        return "The API key is wrong or expired. Please check the .env file."
    except anthropic.RateLimitError:
        return "The service is busy because too many requests were made. Please wait 60 seconds and try again."
    except anthropic.BadRequestError as error:
        if "credit balance" in str(error).lower():
            return "The Anthropic account has no available API credits. Please add credits or upgrade the billing plan."
        return f"The AI service could not process the request: {error}"


def main() -> None:
    question = input("Member question: ").strip()

    if not question:
        print("Please enter a member's question.")
        return

    print("\nAnswer:")
    print(ask_sacco(question))


if __name__ == "__main__":
    main()
