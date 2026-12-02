# Kisumu Pharmacy Chatbot

This command-line chatbot answers common questions for the Kisumu Pharmacy
exercise and retains recent conversation history so follow-up questions have
context.

The app always calls Anthropic Claude. Its separate test module provides a
scripted offline conversation and tests that do not make API requests.
The pharmacy details are exercise data. Staff should confirm medicine stock,
processing times, and any requirements not listed in the prompt.

## Setup

Install the app and test dependencies in the workspace environment:

```bash
python3 -m pip install anthropic python-dotenv pytest
```

For live mode, set `ANTHROPIC_API_KEY` in the workspace `.env` file or your
environment. Never commit the `.env` file or share its contents.

## Run

Run the live Claude chatbot. API usage may incur charges:

```bash
python3 kisumu-pharmacy-chatbot/kisumu_pharmacy_chatbot.py
```

Run the offline test conversation. It needs no API key or internet access:

```bash
python3 kisumu-pharmacy-chatbot/test_kisumu_pharmacy_chatbot.py
```

Run the automated offline tests:

```bash
python3 -m pytest -q kisumu-pharmacy-chatbot/test_kisumu_pharmacy_chatbot.py
```

Save a live conversation only when needed; it may contain health information:

```bash
python3 kisumu-pharmacy-chatbot/kisumu_pharmacy_chatbot.py --save-log pharmacy_chat.json
```