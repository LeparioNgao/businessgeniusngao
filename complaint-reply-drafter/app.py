import os

from flask import Flask, jsonify, render_template, request
from openai import OpenAI

app = Flask(__name__, template_folder="templates")
app.config["MAX_CONTENT_LENGTH"] = 16_384

MAX_COMPLAINT_LENGTH = 5_000
DEFAULT_MODEL = "gpt-4o-mini"
SYSTEM_PROMPT = """You draft professional customer-service replies for small businesses.
Write only the reply, in the same language as the customer's complaint. Be calm,
polite, and concise. Acknowledge the customer's specific issue, apologize for the
experience when appropriate, and give one clear, practical next step. Do not
blame the customer or another party. Do not invent actions already taken, refund
eligibility, compensation, delivery dates, or other business policies. If a fact
is missing, ask for the detail needed to check the issue. Do not promise a
resolution or timeline the business has not confirmed. Aim for 60-120 words."""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/reply", methods=["POST"])
def generate_reply():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Send the complaint as a JSON object."}), 400

    complaint = data.get("complaint")
    if not isinstance(complaint, str) or not complaint.strip():
        return jsonify({"error": "Paste the customer's complaint first."}), 400

    complaint = complaint.strip()
    if len(complaint) > MAX_COMPLAINT_LENGTH:
        return jsonify({"error": "Please keep the complaint under 5,000 characters."}), 400

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return jsonify({"error": "The AI service is not configured yet."}), 503

    try:
        client = OpenAI(api_key=api_key, timeout=30)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", DEFAULT_MODEL),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": complaint},
            ],
            temperature=0.4,
            max_completion_tokens=250,
        )
        reply = response.choices[0].message.content
    except Exception as error:
        app.logger.error("OpenAI reply request failed (%s)", type(error).__name__)
        return jsonify({"error": "A reply could not be generated right now. Please try again."}), 502

    if not reply or not reply.strip():
        return jsonify({"error": "A reply could not be generated right now. Please try again."}), 502

    return jsonify({"reply": reply.strip()})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))