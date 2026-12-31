import hmac
import os
import re
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, abort, g, redirect, render_template, request, session, url_for


BASE_DIR = Path(__file__).resolve().parent
MAX_SQLITE_INTEGER = 9_223_372_036_854_775_807
EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9]"
    r"(?:[A-Za-z0-9-]*[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$"
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    kind TEXT NOT NULL CHECK (kind IN ('sale', 'payment')),
    amount INTEGER NOT NULL CHECK (amount > 0),
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
"""

STATUS_MESSAGES = {
    "customer_added": "Customer saved.",
    "sale_added": "Sale saved. The customer's balance has been updated.",
    "payment_added": "Payment saved. The customer's balance has been updated.",
}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        DATABASE_PATH=os.environ.get(
            "PAINT_GLASS_DATABASE",
            str(BASE_DIR / "data" / "paint_glass_sales.sqlite3"),
        ),
        SECRET_KEY=secrets.token_hex(32),
        SHOP_NAME="Peka Glassmart and Paints Shop",
        TESTING=False,
    )
    if test_config:
        app.config.update(test_config)

    def get_db():
        if "database" not in g:
            path = Path(app.config["DATABASE_PATH"])
            path.parent.mkdir(parents=True, exist_ok=True)
            database = sqlite3.connect(path, timeout=5)
            database.row_factory = sqlite3.Row
            database.execute("PRAGMA foreign_keys = ON")
            database.executescript(SCHEMA)
            g.database = database
        return g.database

    @app.teardown_appcontext
    def close_db(error=None):
        del error
        database = g.pop("database", None)
        if database is not None:
            database.close()

    @app.before_request
    def protect_local_forms():
        if request.method == "POST":
            submitted_token = request.form.get("csrf_token", "")
            expected_token = session.get("csrf_token", "")
            if not expected_token or not hmac.compare_digest(submitted_token, expected_token):
                abort(400)

    @app.context_processor
    def provide_csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return {"csrf_token": session["csrf_token"]}

    def dashboard_response(error=None, form_data=None, status_code=200):
        database = get_db()
        customers = database.execute(
            """
            SELECT c.id, c.name, c.phone, c.email,
                   COALESCE(SUM(
                       CASE WHEN t.kind = 'sale' THEN t.amount
                            WHEN t.kind = 'payment' THEN -t.amount
                            ELSE 0 END
                   ), 0) AS balance
            FROM customers AS c
            LEFT JOIN transactions AS t ON t.customer_id = c.id
            GROUP BY c.id
            ORDER BY c.name COLLATE NOCASE, c.id
            """
        ).fetchall()
        today = datetime.now().astimezone().date().isoformat()
        daily_activity = database.execute(
            """
            SELECT kind, COUNT(*) AS entry_count, SUM(amount) AS total_amount
            FROM transactions
            WHERE substr(created_at, 1, 10) = ?
            GROUP BY kind
            """,
            (today,),
        ).fetchall()
        daily_totals = {
            entry["kind"]: (entry["total_amount"] or 0, entry["entry_count"])
            for entry in daily_activity
        }
        transactions = database.execute(
            """
            SELECT t.kind, t.amount, t.note, t.created_at, c.name AS customer_name
            FROM transactions AS t
            JOIN customers AS c ON c.id = t.customer_id
            ORDER BY t.id DESC
            LIMIT 10
            """
        ).fetchall()
        total_due = sum(customer["balance"] for customer in customers)
        today_sales_total, today_sales_count = daily_totals.get("sale", (0, 0))
        today_payments_total, today_payments_count = daily_totals.get("payment", (0, 0))
        current_hour = datetime.now().astimezone().hour
        greeting = (
            "Good morning"
            if current_hour < 12
            else "Good afternoon"
            if current_hour < 18
            else "Good evening"
        )
        return (
            render_template(
                "index.html",
                shop_name=app.config["SHOP_NAME"],
                customers=customers,
                transactions=transactions,
                total_due=total_due,
                debtor_count=sum(customer["balance"] > 0 for customer in customers),
                today_sales_total=today_sales_total,
                today_sales_count=today_sales_count,
                today_payments_total=today_payments_total,
                today_payments_count=today_payments_count,
                today_label=datetime.now().astimezone().strftime("%A, %d %B %Y"),
                greeting=greeting,
                notice=STATUS_MESSAGES.get(request.args.get("status", "")),
                error=error,
                form_data=form_data or {},
            ),
            status_code,
        )

    def required_text(field, label, max_length):
        value = request.form.get(field, "").strip()
        if not value:
            raise ValueError(f"Enter {label.lower()}.")
        if len(value) > max_length:
            raise ValueError(f"{label} must be {max_length} characters or fewer.")
        return value

    def read_amount(field, label, allow_zero=False):
        value = request.form.get(field, "").strip()
        if not value.isdecimal():
            raise ValueError(f"Enter {label.lower()} as a whole number of KES.")
        if len(value) > 19:
            raise ValueError(f"{label} is too large.")
        amount = int(value)
        if amount > MAX_SQLITE_INTEGER:
            raise ValueError(f"{label} is too large.")
        if amount < 0 or (amount == 0 and not allow_zero):
            qualifier = "zero or more" if allow_zero else "greater than zero"
            raise ValueError(f"{label} must be {qualifier}.")
        return amount

    def find_customer(database, customer_id):
        customer = database.execute(
            "SELECT id, name FROM customers WHERE id = ?", (customer_id,)
        ).fetchone()
        if customer is None:
            raise ValueError("Choose a customer from the list.")
        return customer

    def current_time():
        return datetime.now().astimezone().isoformat(timespec="minutes")

    @app.route("/")
    def home():
        return dashboard_response()

    @app.post("/customers")
    def add_customer():
        try:
            name = required_text("name", "Customer name", 120)
            phone = required_text("phone", "Phone number", 30)
            if not any(character.isdigit() for character in phone):
                raise ValueError("Enter a phone number containing at least one digit.")

            email = request.form.get("email", "").strip()
            if len(email) > 254 or (email and not EMAIL_PATTERN.fullmatch(email)):
                raise ValueError("Enter a valid email address, or leave it blank.")
        except ValueError as error:
            return dashboard_response(error=str(error), form_data=request.form, status_code=400)

        database = get_db()
        with database:
            database.execute(
                "INSERT INTO customers (name, phone, email, created_at) VALUES (?, ?, ?, ?)",
                (name, phone, email, current_time()),
            )
        return redirect(url_for("home", status="customer_added"))

    @app.post("/sales")
    def record_sale():
        try:
            customer_id = int(request.form.get("customer_id", ""))
            total = read_amount("total_amount", "Sale amount")
            paid_now = read_amount("paid_now", "Amount paid now", allow_zero=True)
            if paid_now > total:
                raise ValueError("Amount paid now cannot be more than the sale amount.")
            note = request.form.get("note", "").strip()
            if len(note) > 120:
                raise ValueError("Sale note must be 120 characters or fewer.")
        except ValueError as error:
            return dashboard_response(error=str(error), form_data=request.form, status_code=400)

        database = get_db()
        try:
            customer = find_customer(database, customer_id)
        except ValueError as error:
            return dashboard_response(error=str(error), form_data=request.form, status_code=400)

        with database:
            database.execute(
                "INSERT INTO transactions "
                "(customer_id, kind, amount, note, created_at) VALUES (?, 'sale', ?, ?, ?)",
                (customer["id"], total, note or "Sale", current_time()),
            )
            if paid_now:
                database.execute(
                    "INSERT INTO transactions "
                    "(customer_id, kind, amount, note, created_at) VALUES (?, 'payment', ?, ?, ?)",
                    (customer["id"], paid_now, "Paid at sale", current_time()),
                )
        return redirect(url_for("home", status="sale_added"))

    @app.post("/payments")
    def record_payment():
        try:
            customer_id = int(request.form.get("customer_id", ""))
            amount = read_amount("amount", "Payment amount")
            note = request.form.get("note", "").strip()
            if len(note) > 120:
                raise ValueError("Payment note must be 120 characters or fewer.")
        except ValueError as error:
            return dashboard_response(error=str(error), form_data=request.form, status_code=400)

        database = get_db()
        try:
            customer = find_customer(database, customer_id)
        except ValueError as error:
            return dashboard_response(error=str(error), form_data=request.form, status_code=400)

        balance = database.execute(
            """
            SELECT COALESCE(SUM(
                CASE WHEN kind = 'sale' THEN amount ELSE -amount END
            ), 0) AS balance
            FROM transactions
            WHERE customer_id = ?
            """,
            (customer["id"],),
        ).fetchone()["balance"]
        if balance <= 0:
            return dashboard_response(
                error="This customer has no outstanding balance to pay.",
                form_data=request.form,
                status_code=400,
            )
        if amount > balance:
            return dashboard_response(
                error=f"Payment cannot be more than the outstanding balance of KES {balance:,}.",
                form_data=request.form,
                status_code=400,
            )

        with database:
            database.execute(
                "INSERT INTO transactions "
                "(customer_id, kind, amount, note, created_at) VALUES (?, 'payment', ?, ?, ?)",
                (customer["id"], amount, note or "Payment", current_time()),
            )
        return redirect(url_for("home", status="payment_added"))

    @app.errorhandler(sqlite3.Error)
    def handle_database_error(error):
        app.logger.exception("Local sales database operation failed: %s", error)
        return (
            render_template(
                "error.html",
                shop_name=app.config["SHOP_NAME"],
                message="The local records could not be opened or saved. Close the app and start it again. If the problem continues, do not enter more records and ask for help.",
            ),
            500,
        )

    @app.errorhandler(OSError)
    def handle_file_error(error):
        app.logger.exception("Local sales database file operation failed: %s", error)
        return (
            render_template(
                "error.html",
                shop_name=app.config["SHOP_NAME"],
                message="The local records could not be opened or saved. Check that the app folder is writable, then close and start the app again.",
            ),
            500,
        )

    return app


app = create_app()


if __name__ == "__main__":
    print("Starting the local sales book at http://127.0.0.1:5052")
    app.run(host="127.0.0.1", port=5052, debug=False)
