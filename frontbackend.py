import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

load_dotenv()

app = Flask(__name__, template_folder="templates")
CORS(app)


def extractive_summary(text: str) -> str:
    """Return a short local summary when no OpenAI key is configured."""
    sentences = [
        sentence.strip()
        for sentence in text.replace("\n", " ").split(".")
        if sentence.strip()
    ]

    if not sentences:
        return ""

    summary = ". ".join(sentences[:3])
    return summary if summary.endswith(".") else summary + "."


def summarize_text(text: str) -> str:
    """Use OpenAI when OPENAI_API_KEY is available; otherwise use local text extraction."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return extractive_summary(text)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {
                    "role": "system",
                    "content": "Summarize the user's text clearly and concisely.",
                },
                {"role": "user", "content": text},
            ],
            temperature=0.2,
        )
        summary = response.choices[0].message.content
        return summary.strip() if summary else extractive_summary(text)
    except Exception:
        # Keep the lesson usable if an external API call fails.
        return extractive_summary(text)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/summarize", methods=["POST"])
def summarize():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be JSON."}), 400

    text = data.get("text", "")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "Please enter text to summarize."}), 400

    text = text.strip()
    if len(text) > 10_000:
        return jsonify({"error": "Please keep the text under 10,000 characters."}), 400

    return jsonify({"summary": summarize_text(text)})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)