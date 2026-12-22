# Kenyan Business Brief Workflow

A three-step Python workflow that researches a topic, condenses the findings into exactly five decision-ready points, and formats them as a professional two-paragraph business brief.

## Problem and deliverable

Small agencies and consultancies often need a repeatable way to turn a short topic request into a checked, usable brief. This tool separates research, summarization, and formatting so each stage is easy to inspect or replace. The final output is plain text suitable for review in a terminal or copy into a client document.

## Setup

Requires Python 3.10 or newer.

```bash
cd multistep-ai-workflow
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Add a real `OPENAI_API_KEY` to `.env`. Never commit `.env` or a real key.

## Run

Live model mode:

```bash
python3 multistep_ai_workflow.py "M-Pesa payment trends among Nairobi SMEs"
```

Offline mode, no API key required:

```bash
python3 multistep_ai_workflow.py --offline "Agricultural financing options for smallholder farmers in Rift Valley"
```

Additional test topic:

```bash
python3 multistep_ai_workflow.py "Competitor analysis: Jumia vs Kilimall e-commerce Kenya"
```

## How the pipeline works

1. `research(topic, client)` gathers source-conscious background material.
2. `summarize(raw_text, client)` returns exactly five concise bullet points.
3. `format_output(summary, client)` produces a two-paragraph professional brief.
4. `run_pipeline(topic, client)` connects the three outputs and logs each stage.

Failures identify the stage and write details to `automation.log`. Offline fallbacks allow normal and failure-case testing without an API key.

## Test

```bash
python3 -m unittest -v
```

The tests cover all three lesson topics, normal pipeline ordering, invalid input, provider failure, and offline completion. Model calls are mocked in tests.

## Validation checklist

- A topic moves through all three stages.
- The live response is coherent and suitable for human review.
- Provider or network failures identify the failed step.
- An empty topic is rejected clearly.
- Offline mode completes without credentials.

## Limitations

AI-generated market claims can be inaccurate or become outdated. The research prompt explicitly asks for source names and prohibits invented statistics, but a human must verify facts before client use. The tool does not browse live sources, store briefs, or add a persistent database.
