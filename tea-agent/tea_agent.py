import os
import sys

import anthropic
import requests
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are a practical tea estate harvest advisor for Kericho, Kenya.
Use the get_weather tool when the question involves weather, rain, temperature,
humidity, harvest timing, field conditions, or whether it is safe to harvest.
Do not call the weather tool for general tea knowledge or unrelated questions.

For a harvest recommendation:
- Good conditions: no rain in the next 6 hours, temperature 15-25 C,
  and low humidity.
- Caution or bad conditions: active rain, temperature above 28 C,
  or high humidity.
- Give a short, practical recommendation in plain language.
- State the observed weather values and explain the decision."""

WEATHER_TOOL = {
    "name": "get_weather",
    "description": "Get temperature, humidity, rain forecast, and conditions for a tea estate location.",
    "input_schema": {
        "type": "object",
        "properties": {
            "location": {
                "type": "string",
                "description": "Town or location to check, for example Kericho",
            }
        },
        "required": ["location"],
    },
}


def get_weather(location: str) -> dict:
    """Return the next six-hour forecast for a location from OpenWeather."""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENWEATHER_API_KEY is missing. Add it to the .env file.")

    url = "https://api.openweathermap.org/data/2.5/forecast"
    try:
        response = requests.get(
            url,
            params={"q": location, "appid": api_key, "units": "metric", "cnt": 3},
            timeout=15,
        )
    except requests.RequestException as error:
        raise RuntimeError("Could not connect to the weather service.") from error

    if response.status_code == 401:
        raise RuntimeError("The weather API key is invalid or inactive.")
    if response.status_code == 404:
        raise RuntimeError(f"Location '{location}' was not found.")
    if response.status_code == 429:
        raise RuntimeError("The weather service rate limit was reached. Try again later.")
    if response.status_code != 200:
        raise RuntimeError(f"Weather service returned HTTP {response.status_code}.")

    data = response.json()
    forecasts = data.get("list", [])
    if not forecasts:
        raise RuntimeError("The weather service returned no forecast entries.")

    six_hour_entries = forecasts[:2]
    rain_expected = False
    rain_details = []

    for entry in six_hour_entries:
        main_conditions = [item.get("main", "") for item in entry.get("weather", [])]
        probability = float(entry.get("pop", 0))
        if (probability >= 0.5 or
                any(condition in {"Rain", "Drizzle", "Thunderstorm"} for condition in main_conditions)):
            rain_expected = True
        descriptions = [item.get("description", "") for item in entry.get("weather", [])]
        rain_details.extend(descriptions)

    temperatures = [float(entry["main"]["temp"]) for entry in six_hour_entries]
    humidities = [float(entry["main"]["humidity"]) for entry in six_hour_entries]

    return {
        "location": data["city"]["name"],
        "temperature_c": round(sum(temperatures) / len(temperatures), 1),
        "humidity_percent": round(sum(humidities) / len(humidities)),
        "rain_in_next_6_hours": rain_expected,
        "conditions": ", ".join(dict.fromkeys(rain_details)) or "no rain described",
    }


def ask_tea_agent(question: str, client=None) -> str:
    """Run the Anthropic function-calling loop for one user question."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is missing. Add it to the .env file.")

    if client is None:
        client = anthropic.Anthropic(api_key=api_key)

    messages = [{"role": "user", "content": question}]

    while True:
        try:
            response = client.messages.create(
                model="claude-haiku-4-5",
                max_tokens=512,
                system=SYSTEM_PROMPT,
                tools=[WEATHER_TOOL],
                messages=messages,
            )
        except anthropic.APIConnectionError as error:
            raise RuntimeError("No internet connection. Check your connection and try again.") from error
        except anthropic.AuthenticationError as error:
            raise RuntimeError("The Anthropic API key is wrong or expired.") from error
        except anthropic.RateLimitError as error:
            raise RuntimeError("Anthropic is busy due to rate limits. Try again later.") from error
        except anthropic.BadRequestError as error:
            if "credit balance" in str(error).lower():
                raise RuntimeError("The Anthropic account has no available API credits. Add credits or upgrade the plan.") from error
            raise RuntimeError(f"The AI service could not process the request: {error}") from error

        if response.stop_reason != "tool_use":
            text_blocks = [block.text for block in response.content if getattr(block, "type", None) == "text"]
            if not text_blocks:
                raise RuntimeError("The model did not return a text response.")
            return "\n".join(text_blocks)

        tool_results = []
        for block in response.content:
            if getattr(block, "type", None) != "tool_use":
                continue

            if block.name == "get_weather":
                location = block.input.get("location", "Kericho")
                try:
                    result = get_weather(location)
                    tool_output = str(result)
                except RuntimeError as error:
                    tool_output = f"Weather unavailable: {error}"
            else:
                tool_output = f"Unknown tool: {block.name}"

            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": tool_output,
                }
            )

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})


def main() -> None:
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        try:
            print(f"\nQuestion: {question}")
            print(f"Answer: {ask_tea_agent(question)}")
        except RuntimeError as error:
            print(f"Error: {error}")
        return

    print("Kericho Tea Agent")
    print("Ask a tea, weather, harvest, or field question.")
    print("Enter 'quit' to stop.\n")

    while True:
        question = input("Question: ").strip()
        if not question:
            continue
        if question.lower() in {"quit", "exit", "bye"}:
            print("Goodbye.")
            break

        try:
            answer = ask_tea_agent(question)
            print(f"Answer: {answer}\n")
        except RuntimeError as error:
            print(f"Error: {error}\n")


if __name__ == "__main__":
    main()
