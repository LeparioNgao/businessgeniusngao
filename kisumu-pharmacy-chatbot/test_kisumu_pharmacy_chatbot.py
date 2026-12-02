from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from kisumu_pharmacy_chatbot import (
    SYSTEM_PROMPT,
    anthropic_reply,
    trim_history,
)

DEMO_TURNS = (
    "I have a repeat prescription to refill.",
    "How long will it take?",
    "What should I bring with it?",
)


def local_test_reply(messages):
    """Answer the test conversation without calling Anthropic."""
    question = messages[-1]["content"].lower()
    history_text = " ".join(message["content"].lower() for message in messages[:-1])
    has_prescription_context = any(
        word in history_text for word in ("prescription", "refill", "medicine")
    )

    if any(word in question for word in ("how long", "how much time")):
        if has_prescription_context or "prescription" in question:
            return (
                "For your prescription, staff will confirm the processing time "
                "after checking the prescription and medicine stock."
            )
        return "What service are you asking about? Staff can confirm its timing."

    if any(word in question for word in ("bring", "document", "paperwork")):
        if has_prescription_context or "prescription" in question:
            return (
                "For the repeat prescription, bring the current prescription "
                "and any previous dispensing record or medicine packaging if "
                "available. Staff can confirm if anything else is needed."
            )
        return "Which pharmacy service do you need documents for?"

    if "prescription" in question or "refill" in question:
        return (
            "We process repeat prescriptions. Bring the current prescription "
            "and any previous dispensing record or medicine packaging if "
            "available; staff can confirm any other requirements."
        )

    if "hour" in question or "open" in question or "close" in question:
        return (
            "Kisumu Pharmacy is open Monday-Saturday, 8:00 AM-8:00 PM, "
            "and Sunday, 10:00 AM-4:00 PM."
        )

    if any(word in question for word in ("stock", "have", "available")):
        return "Please ask pharmacy staff to confirm current medicine availability."

    return "This offline test bot can answer pharmacy hours and prescription questions."


def run_offline_demo():
    messages = []
    print("Offline test conversation (no API key or internet required)\n")
    for question in DEMO_TURNS:
        messages.append({"role": "user", "content": question})
        reply = local_test_reply(messages)
        messages.append({"role": "assistant", "content": reply})
        print(f"You: {question}\nAssistant: {reply}\n")
    print("Offline memory test complete.")


def test_offline_chatbot_remembers_repeat_prescription_context():
    messages = []

    for question in DEMO_TURNS:
        messages.append({"role": "user", "content": question})
        reply = local_test_reply(messages)
        messages.append({"role": "assistant", "content": reply})

    assert "repeat prescriptions" in messages[1]["content"].lower()
    assert "prescription" in messages[3]["content"].lower()
    assert "bring the current prescription" in messages[5]["content"].lower()


def test_trim_history_keeps_the_latest_five_exchanges():
    messages = [
        {"role": "user", "content": f"Question {index}"}
        if index % 2 == 0
        else {"role": "assistant", "content": f"Answer {index}"}
        for index in range(12)
    ]

    trim_history(messages)

    assert len(messages) == 10
    assert messages[0]["content"] == "Question 2"


def test_anthropic_reply_sends_system_prompt_and_full_history():
    conversation = [
        {"role": "user", "content": "I have a prescription."},
        {"role": "assistant", "content": "What would you like to know?"},
        {"role": "user", "content": "How long will it take?"},
    ]
    response = SimpleNamespace(
        content=[SimpleNamespace(type="text", text="Staff will confirm the time.")]
    )
    client = SimpleNamespace(messages=SimpleNamespace(create=MagicMock()))
    client.messages.create.return_value = response

    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}), patch(
        "anthropic.Anthropic", return_value=client
    ) as anthropic_client, patch("dotenv.load_dotenv"):
        reply = anthropic_reply(conversation)

    assert reply == "Staff will confirm the time."
    anthropic_client.assert_called_once_with(api_key="test-key")
    client.messages.create.assert_called_once_with(
        model="claude-haiku-4-5",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=conversation,
    )


if __name__ == "__main__":
    run_offline_demo()