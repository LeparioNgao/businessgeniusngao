from flask import Flask, jsonify, request, render_template

app = Flask(__name__)

CUSTOMER_BALANCES = {
    "john kamau": 12500,
    "mary wanjiku": 8750,
    "david otieno": 24000,
    "grace mwikali": 5600,
    "samuel kiptoo": 15800,
}


@app.route("/")
def home():
    return render_template("index.html", shop_name="Eldoret Hardware & Tools")


@app.route("/api/balance")
def get_balance():
    customer = request.args.get("customer", "").strip().lower()

    if not customer:
        return jsonify({"error": "Customer name is required."}), 400

    if customer not in CUSTOMER_BALANCES:
        return jsonify({
            "customer": customer,
            "error": "Customer not found.",
        }), 404

    return jsonify({
        "customer": customer.title(),
        "balance": CUSTOMER_BALANCES[customer],
        "currency": "KES",
    })


if __name__ == "__main__":
    app.run(debug=True, port=5051)
