# Matatu SACCO Thika Assistant

A Python command-line tool for answering common Matatu SACCO questions in Thika.

It uses Anthropic Claude to provide clear answers about:

- A member's balance
- The next scheduled meeting
- Registration, monthly, and share contribution fees

The balance instructions do not expose or invent personal financial information. Members are asked to provide their name and membership number privately to the secretary.

## Setup

From this folder:

```bash
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and replace `your_key_here` with a valid Anthropic API key.

## Run the assistant

```bash
python3 sacco_assistant.py
```

Example:

```text
Member question: What is my balance?
```

## Test common questions

The test script sends five different ways of asking about an account balance:

```bash
python3 test_questions.py
```

## Security

Never commit `.env`. The `.gitignore` file prevents the API key file from being added to Git.

API usage requires a funded Anthropic account with available credits.
