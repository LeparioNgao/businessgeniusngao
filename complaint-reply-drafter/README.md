# Reply Desk

Reply Desk turns a customer's complaint into a concise, professional reply draft. It acknowledges the customer's issue, keeps the tone courteous, and proposes a practical next step without assigning blame or inventing a refund, timeline, or promise. The business reviews and sends the reply; the tool never sends messages.

## Live Demo

[Open Reply Desk](https://customer-complaint-u7tt.onrender.com).

The web service is live. Reply generation currently requires available quota on the configured OpenAI API project; the latest live request returned `RateLimitError`.

## What it does

- Accepts a complaint in one text box and generates a reply with one button.
- Keeps the draft on the same page for review.
- Supports up to 5,000 characters and returns clear validation and provider errors.
- Does not store submitted complaints or generated replies.
- Sends the complaint text to OpenAI to generate the draft. Do not paste payment credentials or other sensitive personal information.

## Run locally

Requires Python 3.10 or newer and an OpenAI API key.

```bash
cd complaint-reply-drafter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="gpt-4o-mini"
python app.py
```

Open `http://127.0.0.1:5000`.

## Deploy to Render

Create a Web Service from `LeparioNgao/businessgeniusngao` and set:

- Root Directory: `complaint-reply-drafter`
- Runtime: Python 3
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`
- Environment variable: `OPENAI_API_KEY` (enter the value privately in Render)
- Optional environment variable: `OPENAI_MODEL` (defaults to `gpt-4o-mini`)

Never commit a real API key. After deploying, check the page, generate replies for varied complaint types, and confirm the draft text is returned from the live service.

## Test

```bash
python -m unittest -v
```

The tests cover three complaint scenarios, invalid input, missing API configuration, and provider failure. Model responses are mocked, so the automated suite does not incur API charges.

## Example

Complaint: “My order was supposed to arrive yesterday, and nobody has updated me.”

Expected draft style: acknowledge the delay, apologize for the experience, and ask for an order reference to check status. The tool must not claim that a refund or delivery time has been approved.

## Branded client version

Estimated one-time price: **KES 15,000** for a small business-branded version with the client's logo, colors, contact details, preferred tone, and deployment to one Render service. This estimate excludes OpenAI usage charges, persistent storage, staff accounts, WhatsApp integration, and ongoing support; those can be quoted separately.

## Limitations

- A generated draft can be inaccurate; a staff member must review it before sending.
- OpenAI API availability and usage charges apply.
- No customer conversation history, database, authentication, or automatic sending is included.