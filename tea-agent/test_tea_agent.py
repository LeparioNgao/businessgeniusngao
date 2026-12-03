import os
import sys
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(__file__))

from tea_agent import ask_tea_agent, get_weather


class FakeText:
    type = "text"

    def __init__(self, text):
        self.text = text


class FakeToolUse:
    type = "tool_use"

    def __init__(self, tool_id, name, input_data):
        self.id = tool_id
        self.name = name
        self.input = input_data


class FakeResponse:
    def __init__(self, stop_reason, content):
        self.stop_reason = stop_reason
        self.content = content


class FakeMessages:
    def __init__(self, responses):
        self.responses = iter(responses)

    def create(self, **kwargs):
        return next(self.responses)


class FakeAnthropic:
    def __init__(self, responses):
        self.messages = FakeMessages(responses)


def test_get_weather_summarizes_next_six_hours():
    forecast = {
        "city": {"name": "Kericho"},
        "list": [
            {"main": {"temp": 19.0, "humidity": 68}, "pop": 0.1,
             "weather": [{"main": "Clouds", "description": "broken clouds"}]},
            {"main": {"temp": 21.0, "humidity": 72}, "pop": 0.2,
             "weather": [{"main": "Clouds", "description": "scattered clouds"}]},
        ],
    }

    class FakeResponse:
        status_code = 200

        def json(self):
            return forecast

    with patch.dict(os.environ, {"OPENWEATHER_API_KEY": "test-key"}), patch(
        "tea_agent.requests.get", return_value=FakeResponse()
    ):
        result = get_weather("Kericho")

    assert result["location"] == "Kericho"
    assert result["temperature_c"] == 20.0
    assert result["humidity_percent"] == 70
    assert result["rain_in_next_6_hours"] is False


def test_agent_calls_weather_for_harvest_question():
    tool_response = FakeResponse(
        "tool_use",
        [FakeToolUse("tool-1", "get_weather", {"location": "Kericho"})],
    )
    final_response = FakeResponse("end_turn", [FakeText("Good for harvesting.")])

    with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}), patch(
        "tea_agent.get_weather",
        return_value={
            "location": "Kericho",
            "temperature_c": 20,
            "humidity_percent": 65,
            "rain_in_next_6_hours": False,
            "conditions": "broken clouds",
        },
    ):
        answer = ask_tea_agent(
            "Is today good for harvesting tea in Kericho?",
            client=FakeAnthropic([tool_response, final_response]),
        )

    assert answer == "Good for harvesting."


def test_agent_does_not_call_weather_for_general_question():
    final_response = FakeResponse("end_turn", [FakeText("Black tea is fully oxidized.")])

    with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}), patch(
        "tea_agent.get_weather"
    ) as weather_mock:
        answer = ask_tea_agent(
            "What is black tea?",
            client=FakeAnthropic([final_response]),
        )

    assert answer == "Black tea is fully oxidized."
    weather_mock.assert_not_called()


def test_agent_does_not_call_weather_for_unrelated_question():
    final_response = FakeResponse("end_turn", [FakeText("Clean boots with a brush and mild soap.")])

    with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}), patch(
        "tea_agent.get_weather"
    ) as weather_mock:
        answer = ask_tea_agent(
            "How should I wash and care for my field boots?",
            client=FakeAnthropic([final_response]),
        )

    assert answer == "Clean boots with a brush and mild soap."
    weather_mock.assert_not_called()


def run_fake_conversation() -> None:
    """Talk to the agent with fake Anthropic responses and fake weather data."""
    print("Kericho Tea Agent - Fake Conversation Mode")
    print("No API credits or internet access are required.")
    print("Type 'quit' to exit.\n")

    fake_weather = {
        "location": "Kericho",
        "temperature_c": 20,
        "humidity_percent": 65,
        "rain_in_next_6_hours": False,
        "conditions": "broken clouds",
    }

    while True:
        question = input("You: ").strip()
        if not question:
            continue
        if question.lower() in {"quit", "exit", "bye"}:
            print("Agent: Goodbye.")
            break

        lowered = question.lower()

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}), patch(
            "tea_agent.get_weather", return_value=fake_weather
        ) as weather_mock:
            weather_words = (
                "weather", "rain", "temperature", "humidity",
                "harvest", "picking", "conditions",
            )

            if any(word in lowered for word in weather_words):
                tool_response = FakeResponse(
                    "tool_use",
                    [FakeToolUse("tool-1", "get_weather", {"location": "Kericho"})],
                )
                final_response = FakeResponse(
                    "end_turn",
                    [FakeText(
                        "The fake weather report shows 20 C, 65% humidity, and no rain "
                        "in the next six hours. These are good tea-harvesting conditions."
                    )],
                )
                answer = ask_tea_agent(
                    question,
                    client=FakeAnthropic([tool_response, final_response]),
                )
                print("Agent: " + answer)
                print("[Fake weather tool was called]\n")

            elif "black tea" in lowered:
                final_response = FakeResponse(
                    "end_turn",
                    [FakeText("Black tea is fully oxidized, giving it a darker color and stronger flavor.")],
                )
                answer = ask_tea_agent(
                    question,
                    client=FakeAnthropic([final_response]),
                )
                print("Agent: " + answer)
                print("[Weather tool was not called]\n")

            else:
                final_response = FakeResponse(
                    "end_turn",
                    [FakeText("I can answer this without checking the weather. Please give me more tea-field details.")],
                )
                answer = ask_tea_agent(
                    question,
                    client=FakeAnthropic([final_response]),
                )
                print("Agent: " + answer)
                print("[Weather tool was not called]\n")


if __name__ == "__main__":
    run_fake_conversation()
