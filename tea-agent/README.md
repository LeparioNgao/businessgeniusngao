# Kericho Tea Estate Agent

A Python tool-using AI agent that recommends whether tea harvest conditions are suitable in Kericho.

## What it does

- Accepts a question from the command line or interactive script.
- Calls OpenWeather's forecast API when the question depends on weather or harvest conditions.
- Uses Claude function calling to decide whether a tool is needed.
- Sends the weather result back to Claude for a plain-language recommendation.

## Harvest rules

- Good: no rain in the next six hours, temperature between 15-25 C, and low humidity.
- Bad or caution: active rain, temperature above 28 C, or high humidity.

## Setup

From the workspace root:

```bash
.venv/bin/pip install anthropic requests python-dotenv pytest
```

Add these variables to the workspace `.env` file:

```text
ANTHROPIC_API_KEY=your_anthropic_key
OPENWEATHER_API_KEY=your_openweather_key
```

## Run

```bash
.venv/bin/python tea-agent/tea_agent.py
```

This opens a conversation loop. Type a question and press Enter; type `quit` to stop.

Ask one custom question:

```bash
.venv/bin/python tea-agent/tea_agent.py "Is today good for harvesting tea in Kericho?"
```

## Run Without API Credits

You can have a fake conversation using the test file:

```bash
.venv/bin/python tea-agent/test_tea_agent.py
```

This mode uses simulated Anthropic responses and simulated Kericho weather data. Type `quit` to exit.

The normal pytest suite remains available for validation:

## Test

```bash
.venv/bin/python -m pytest -q tea-agent/test_tea_agent.py
```

Pytest verifies the agent with fake responses, ensuring that it behaves as expected without making actual API calls.
