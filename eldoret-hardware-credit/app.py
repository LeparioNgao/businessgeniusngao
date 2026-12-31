from pathlib import Path
import csv, logging, time, re

from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    filename=BASE_DIR / "app.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
LOGGER = logging.getLogger(__name__)
MAX_CUSTOMER_LENGTH = 100
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$")
simulate_server_error = False


def load_config():
    """Read client settings from config.env without requiring extra packages."""
    config = {}
    config_path = BASE_DIR / "config.env"

    if not config_path.exists():
        LOGGER.warning("Configuration file missing: %s", config_path)
        return config

    try:
        for raw_line in config_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            config[key.strip()] = value.strip().strip('"').strip("'")
    except OSError:
        LOGGER.exception("Could not read config.env")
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


def load_customer_balances(max_retries: int = 3):
    """Load balances and optional customer emails, retrying transient read failures."""
    data_path = Path(DATA_FILE)
    if not data_path.is_absolute():
        data_path = BASE_DIR / data_path

    if not data_path.exists():
        LOGGER.error("Balance file missing. Input: %r", DATA_FILE)
        raise ValueError(
            f"Could not find the customer balance file. Check DATA_FILE in config.env (looking for '{data_path.name}')."
        )

    last_error = None
    for attempt in range(max_retries):
        try:
            balances = {}
            with data_path.open("r", encoding="utf-8", newline="") as csv_file:
                reader = csv.DictReader(csv_file)
                if not reader.fieldnames or not {"customer", "balance"}.issubset(reader.fieldnames):
                    raise ValueError(
                        "The customer balance file must contain 'customer' and 'balance' columns."
                    )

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

                    email = (row.get("email") or "").strip()
                    if email and (len(email) > 254 or not EMAIL_PATTERN.fullmatch(email)):
                        raise ValueError(f"An email address is invalid on line {line_number} in the balance file.")

                    key = normalize_customer_name(customer)
                    if key in balances:
                        raise ValueError(f"Duplicate customer '{customer}' in the balance file.")
                    balances[key] = {"balance": balance, "email": email}

            if not balances:
                raise ValueError("The customer balance file is empty. Add at least one customer.")

            return balances

        except (OSError, csv.Error) as error:
            last_error = error
            LOGGER.warning(
                "CSV read failed on attempt %d/%d | input: %r | error: %s",
                attempt + 1,
                max_retries,
                DATA_FILE,
                error,
            )
            if attempt + 1 < max_retries:
                time.sleep(2 ** attempt)

        except ValueError as error:
            LOGGER.error("Invalid customer balance file | input: %r | error: %s", DATA_FILE, error)
            raise

    LOGGER.error("CSV read failed after %d attempts | input: %r | error: %s", max_retries, DATA_FILE, last_error)
    raise ValueError("Could not read the customer balance file. Check that it exists and is not open in another program.")


def normalize_customer_name(customer: str) -> str:
    return re.sub(r"[^\w\s]", "", customer, flags=re.UNICODE).strip().lower()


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
        LOGGER.error("Balance lookup rejected because startup failed | input: %r", request.args.get("customer", ""))
        return jsonify({"error": STARTUP_ERROR}), 500

    if simulate_server_error:
        LOGGER.error("Simulated balance service failure | input: %r", request.args.get("customer", "")[:200])
        return jsonify({"error": "The balance service is temporarily unavailable. Please try again."}), 500

    customer = request.args.get("customer", "").strip()

    if not customer:
        LOGGER.warning("Balance lookup received empty input | input: %r", customer)
        return jsonify({"error": "Customer name is required. Please enter a name and try again."}), 400

    if len(customer) > MAX_CUSTOMER_LENGTH:
        LOGGER.warning("Balance lookup received long input | input: %r", customer[:200])
        return jsonify({"error": f"The customer name is too long. Use {MAX_CUSTOMER_LENGTH} characters or fewer."}), 400

    customer_key = normalize_customer_name(customer)

    if customer_key not in CUSTOMER_BALANCES:
        LOGGER.warning("Customer not found | input: %r", customer[:200])
        return jsonify({
            "customer": customer.title(),
            "error": "Customer not found. Check the spelling or choose another name.",
        }), 404

    return jsonify({
        "customer": customer.title(),
        "balance": CUSTOMER_BALANCES[customer_key]["balance"],
        "email": CUSTOMER_BALANCES[customer_key]["email"],
        "currency": "KES",
    })


if __name__ == "__main__":
    if STARTUP_ERROR:
        print(f"Setup error: {STARTUP_ERROR}")
    else:
        print(f"Starting {SHOP_NAME} at http://{HOST}:{PORT}")
        app.run(host=HOST, port=PORT, debug=False)
