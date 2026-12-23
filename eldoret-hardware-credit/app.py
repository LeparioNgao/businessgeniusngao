from pathlib import Path
import csv

from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent


def load_config():
    """Read client settings from config.env without requiring extra packages."""
    config = {}
    config_path = BASE_DIR / "config.env"

    if not config_path.exists():
        return config

    try:
        for raw_line in config_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            config[key.strip()] = value.strip().strip('"').strip("'")
    except OSError:
        return {"__config_error": "Could not read config.env. Please restore the configuration file."}

    return config


CONFIG = load_config()
SHOP_NAME = CONFIG.get("SHOP_NAME", "Eldoret Hardware & Tools")
DATA_FILE = CONFIG.get("DATA_FILE", "customer_balances.csv")
HOST = CONFIG.get("HOST", "127.0.0.1")

try:
    PORT = int(CONFIG.get("PORT", "5051"))
    if not 1 <= PORT <= 65535:
        raise ValueError
except (TypeError, ValueError):
    PORT = 5051


def load_customer_balances():
    """Load the balance CSV and return a friendly startup error if it is invalid."""
    data_path = Path(DATA_FILE)
    if not data_path.is_absolute():
        data_path = BASE_DIR / data_path

    if not data_path.exists():
        raise ValueError(
            f"Could not find the customer balance file. Check DATA_FILE in config.env (looking for '{data_path.name}')."
        )

    balances = {}
    try:
        with data_path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if not reader.fieldnames or not {"customer", "balance"}.issubset(reader.fieldnames):
                raise ValueError

            for line_number, row in enumerate(reader, start=2):
                customer = (row.get("customer") or "").strip()
                balance_text = (row.get("balance") or "").strip()

                if not customer:
                    raise ValueError(f"A customer name is blank in the balance file on line {line_number}.")

                try:
                    balance = int(balance_text)
                except ValueError:
                    raise ValueError(
                        f"The balance for '{customer}' is not a whole number. Check line {line_number} in the balance file."
                    )

                if balance < 0:
                    raise ValueError(
                        f"The balance for '{customer}' cannot be negative. Check line {line_number} in the balance file."
                    )

                key = customer.lower()
                if key in balances:
                    raise ValueError(f"Duplicate customer '{customer}' in the balance file.")
                balances[key] = balance
    except (OSError, csv.Error):
        raise ValueError("Could not read the customer balance file. Check that it exists and is not open in another program.")

    if not balances:
        raise ValueError("The customer balance file is empty. Add at least one customer.")

    return balances


try:
    CUSTOMER_BALANCES = load_customer_balances()
    STARTUP_ERROR = ""
except ValueError as error:
    CUSTOMER_BALANCES = {}
    STARTUP_ERROR = str(error)


@app.route("/")
def home():
    return render_template("index.html", shop_name=SHOP_NAME, startup_error=STARTUP_ERROR)


@app.route("/api/balance")
def get_balance():
    if STARTUP_ERROR:
        return jsonify({"error": STARTUP_ERROR}), 500

    customer = request.args.get("customer", "").strip()

    if not customer:
        return jsonify({"error": "Customer name is required. Please enter a name and try again."}), 400

    if len(customer) > 100:
        return jsonify({"error": "The customer name is too long. Use 100 characters or fewer."}), 400

    customer_key = customer.lower()

    if customer_key not in CUSTOMER_BALANCES:
        return jsonify({
            "customer": customer.title(),
            "error": "Customer not found. Check the spelling or choose another name.",
        }), 404

    return jsonify({
        "customer": customer.title(),
        "balance": CUSTOMER_BALANCES[customer_key],
        "currency": "KES",
    })


if __name__ == "__main__":
    if STARTUP_ERROR:
        print(f"Setup error: {STARTUP_ERROR}")
    else:
        print(f"Starting {SHOP_NAME} at http://{HOST}:{PORT}")
        app.run(host=HOST, port=PORT, debug=False)
