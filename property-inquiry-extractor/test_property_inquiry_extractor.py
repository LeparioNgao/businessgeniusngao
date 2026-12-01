import json
from unittest.mock import patch

from property_inquiry_extractor import extract_inquiry


class FakeText:
    def __init__(self, text):
        self.text = text


class FakeResponse:
    def __init__(self, text):
        self.content = [FakeText(text)]


class FakeMessages:
    def __init__(self, responses):
        self.responses = iter(responses)

    def create(self, **kwargs):
        return next(self.responses)


class FakeAnthropic:
    def __init__(self, responses):
        self.messages = FakeMessages(responses)


def test_extracts_three_inquiry_shapes():
    outputs = [
        {"property_type":"house","bedrooms":3,"location":"Kileleshwa","budget_kes":80000,"rental_or_sale":"rental"},
        {"property_type":"bedsitter","bedrooms":1,"location":"Westlands","budget_kes":20000,"rental_or_sale":"rental"},
        {"property_type":"apartment","bedrooms":2,"location":None,"budget_kes":None,"rental_or_sale":"sale"},
    ]

    fake_responses = [FakeResponse(json.dumps(item)) for item in outputs]

    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}), patch(
        "property_inquiry_extractor.anthropic.Anthropic",
        return_value=FakeAnthropic(fake_responses),
    ):
        for inquiry, expected in zip([
            "A 3-bedroom house in Kileleshwa for 80k per month",
            "A bedsitter near Westlands under 20k",
            "I want to buy a 2-bedroom apartment",
        ], outputs):
            assert extract_inquiry(inquiry) == expected


def run_mock_answers():
    """Demonstrate questions and answers without spending API credits."""
    inquiries = [
        "A 3-bedroom house in Kileleshwa for 80k per month",
        "A bedsitter near Westlands under 20k",
        "I want to buy a 2-bedroom apartment",
    ]
    answers = [
        {"property_type":"house","bedrooms":3,"location":"Kileleshwa","budget_kes":80000,"rental_or_sale":"rental"},
        {"property_type":"bedsitter","bedrooms":1,"location":"Westlands","budget_kes":20000,"rental_or_sale":"rental"},
        {"property_type":"apartment","bedrooms":2,"location":None,"budget_kes":None,"rental_or_sale":"sale"},
    ]

    fake_responses = [FakeResponse(json.dumps(answer)) for answer in answers]

    with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}), patch(
        "property_inquiry_extractor.anthropic.Anthropic",
        return_value=FakeAnthropic(fake_responses),
    ):
        for inquiry, answer in zip(inquiries, answers):
            result = extract_inquiry(inquiry)
            print(f"\nQuestion: {inquiry}")
            print("Answer:")
            for field, value in result.items():
                print(f"  {field}: {value}")


def run_interactive_mode():
    """Ask the user for a live inquiry and call the Anthropic API."""
    print("Enter a property inquiry. Press Enter with no text to stop.")

    while True:
        inquiry = input("\nQuestion: ").strip()
        if not inquiry:
            break

        try:
            answer = extract_inquiry(inquiry)
        except RuntimeError as error:
            print(f"Error: {error}")
            continue

        print("Answer:")
        for field, value in answer.items():
            print(f"  {field}: {value}")


if __name__ == "__main__":
    print("Choose test mode:")
    print("1. Mock questions and answers (no API credits)")
    print("2. Ask a live Anthropic API question")

    mode = input("Mode: ").strip()
    if mode == "1":
        run_mock_answers()
    elif mode == "2":
        run_interactive_mode()
    else:
        print("Please enter 1 or 2.")
