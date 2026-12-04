# Chama FAQ Bot

A command-line assistant that answers routine Chama questions from an approved, editable JSON knowledge base.

## What it does

It answers questions about meeting schedules, monthly contributions, fines, loan rules, membership, records, and meeting agendas. It keeps a short conversation history and directs personal balances, disputes, and unlisted matters to the secretary or treasurer.

## Setup

```bash
python3 -m pip install openai python-dotenv pytest
```

For live mode, create or update `.env` in the workspace root:

```text
OPENAI_API_KEY=your-key-here
```

Never commit or share `.env`. API usage may incur charges.

## Run

Interactive offline demo (no API key needed):

```bash
python3 chama-faq-bot/chama_faq_bot.py --offline
```

One offline answer:

```bash
python3 chama-faq-bot/chama_faq_bot.py --offline --question "When is the next meeting?"
```

Live OpenAI mode:

```bash
python3 chama-faq-bot/chama_faq_bot.py
```

## Example

```text
Member: What happens if I miss a meeting?
Assistant: A meeting absence is fined KES 300 unless notice is given to the secretary before the meeting.
```

## Customize rules

Edit `knowledge_base.json`, then test the bot again. Replace every sample rule with approved chama rules before real member use.

## Test

```bash
python3 -m pytest -q chama-faq-bot/test_chama_faq_bot.py
```
