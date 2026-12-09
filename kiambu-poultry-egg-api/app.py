from datetime import date

from flask import Flask, jsonify, render_template, request

app = Flask(__name__, template_folder="templates")

# The exercise intentionally keeps records in memory.
# Restarting the server clears the records.
egg_records = []


def validate_record(data):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    shed = data.get("shed")
    record_date = data.get("date")
    count = data.get("count")

    if not isinstance(shed, str) or not shed.strip():
        return "shed is required and must be a non-empty string"

    if not isinstance(record_date, str):
        return "date is required and must use YYYY-MM-DD format"

    try:
        date.fromisoformat(record_date)
    except ValueError:
        return "date must use a valid YYYY-MM-DD format"

    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        return "count is required and must be a non-negative integer"

    return None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/eggs", methods=["POST"])
def log_eggs():
    data = request.get_json(silent=True)
    error = validate_record(data)
    if error:
        return jsonify({"error": error}), 400

    record = {
        "id": len(egg_records) + 1,
        "shed": data["shed"].strip(),
        "date": data["date"],
        "count": data["count"],
    }
    egg_records.append(record)
    return jsonify(record), 201


@app.route("/api/eggs", methods=["GET"])
def get_eggs():
    running_total = sum(record["count"] for record in egg_records)
    return jsonify({
        "records": egg_records,
        "running_total": running_total,
    })


if __name__ == "__main__":
    app.run(debug=True)
