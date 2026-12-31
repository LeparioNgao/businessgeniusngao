import re
import sqlite3

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(tmp_path / "pilot.sqlite3"),
        }
    )


@pytest.fixture
def client(app):
    return app.test_client()


def token_for(client):
    response = client.get("/")
    match = re.search(rb'name="csrf_token" value="([^"]+)"', response.data)
    assert match
    return match.group(1).decode()


def post_form(client, path, data):
    form_data = {**data, "csrf_token": token_for(client)}
    return client.post(path, data=form_data, follow_redirects=True)


def add_customer(client, name="Test Customer", phone="0712345678", email=""):
    return post_form(
        client,
        "/customers",
        {"name": name, "phone": phone, "email": email},
    )


def saved_customer_id(app):
    with sqlite3.connect(app.config["DATABASE_PATH"]) as database:
        return database.execute("SELECT id FROM customers").fetchone()[0]


def test_home_page_is_ready_for_first_use(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Sales desk" in response.data
    assert b"Your customer book is ready" in response.data
    assert b"id=\"outstanding-total\"" in response.data
    assert b"id=\"customer-count\"" in response.data


def test_shop_branding_uses_the_owner_provided_name(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"<title>Peka Glassmart and Paints Shop | Sales desk</title>" in response.data
    assert b"aria-label=\"Peka Glassmart and Paints Shop sales dashboard\"" in response.data


def test_customer_contact_is_saved_and_displayed(client):
    response = add_customer(
        client,
        name="Amina Customer",
        phone="+254 712 345 678",
        email="amina@example.co.ke",
    )

    assert response.status_code == 200
    assert b"Customer saved." in response.data
    assert b"Amina Customer" in response.data
    assert b"+254 712 345 678" in response.data
    assert b"amina@example.co.ke" in response.data


@pytest.mark.parametrize(
    ("name", "phone", "email", "message"),
    [
        ("", "0712345678", "", "Enter customer name"),
        ("Amina", "", "", "Enter phone number"),
        ("Amina", "no digits", "", "at least one digit"),
        ("Amina", "0712345678", "invalid-email", "valid email address"),
    ],
)
def test_invalid_customer_details_are_not_saved(client, name, phone, email, message):
    response = post_form(
        client,
        "/customers",
        {"name": name, "phone": phone, "email": email},
    )

    assert response.status_code == 400
    assert message.encode() in response.data
    assert b"Your customer book is ready" in response.data


def test_customer_name_is_escaped_in_the_browser(client):
    response = add_customer(client, name="<script>alert(1)</script>")

    assert response.status_code == 200
    assert b"&lt;script&gt;" in response.data
    assert b"<script>alert(1)</script>" not in response.data


def test_sale_with_partial_payment_calculates_outstanding_balance(app, client):
    add_customer(client)
    customer_id = saved_customer_id(app)

    response = post_form(
        client,
        "/sales",
        {
            "customer_id": str(customer_id),
            "total_amount": "6000",
            "paid_now": "2000",
            "note": "Paint and window glass",
        },
    )

    assert response.status_code == 200
    assert b"Sale saved." in response.data
    assert b"KES 4,000" in response.data
    assert b"Paint and window glass" in response.data


def test_sale_with_no_payment_records_full_amount_as_due(app, client):
    add_customer(client)
    customer_id = saved_customer_id(app)

    response = post_form(
        client,
        "/sales",
        {"customer_id": str(customer_id), "total_amount": "1800", "paid_now": "0"},
    )

    assert response.status_code == 200
    assert b"KES 1,800" in response.data


@pytest.mark.parametrize(
    ("total", "paid", "message"),
    [
        ("0", "0", "greater than zero"),
        ("10.50", "0", "whole number"),
        ("100", "101", "cannot be more"),
        ("100", "-1", "whole number"),
        ("9" * 20, "0", "too large"),
    ],
)
def test_invalid_sale_values_do_not_create_transactions(app, client, total, paid, message):
    add_customer(client)
    customer_id = saved_customer_id(app)

    response = post_form(
        client,
        "/sales",
        {"customer_id": str(customer_id), "total_amount": total, "paid_now": paid},
    )

    assert response.status_code == 400
    assert message.encode() in response.data
    with sqlite3.connect(app.config["DATABASE_PATH"]) as database:
        assert database.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0


def test_payment_reduces_balance_and_appears_in_history(app, client):
    add_customer(client)
    customer_id = saved_customer_id(app)
    post_form(
        client,
        "/sales",
        {"customer_id": str(customer_id), "total_amount": "6000", "paid_now": "0"},
    )

    response = post_form(
        client,
        "/payments",
        {"customer_id": str(customer_id), "amount": "2500", "note": "Cash payment"},
    )

    assert response.status_code == 200
    assert b"Payment saved." in response.data
    assert b"KES 3,500" in response.data
    assert b"Cash payment" in response.data


def test_overpayment_is_rejected_without_changing_balance(app, client):
    add_customer(client)
    customer_id = saved_customer_id(app)
    post_form(
        client,
        "/sales",
        {"customer_id": str(customer_id), "total_amount": "400", "paid_now": "0"},
    )

    response = post_form(
        client,
        "/payments",
        {"customer_id": str(customer_id), "amount": "401"},
    )

    assert response.status_code == 400
    assert b"cannot be more than the outstanding balance of KES 400" in response.data
    assert b"KES 400" in response.data
    with sqlite3.connect(app.config["DATABASE_PATH"]) as database:
        assert database.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 1


def test_payment_is_rejected_when_customer_has_no_balance(app, client):
    add_customer(client)
    customer_id = saved_customer_id(app)

    response = post_form(
        client,
        "/payments",
        {"customer_id": str(customer_id), "amount": "100"},
    )

    assert response.status_code == 400
    assert b"no outstanding balance" in response.data


def test_unknown_customer_cannot_receive_a_sale(client):
    response = post_form(
        client,
        "/sales",
        {"customer_id": "999", "total_amount": "100", "paid_now": "0"},
    )

    assert response.status_code == 400
    assert b"Choose a customer from the list" in response.data


def test_invalid_csrf_token_is_rejected(client):
    response = client.post(
        "/customers",
        data={"csrf_token": "wrong", "name": "Amina", "phone": "0712345678"},
    )

    assert response.status_code == 400


def test_database_error_has_plain_language_restart_instructions(tmp_path):
    database_path = tmp_path / "not-a-database"
    database_path.mkdir()
    app = create_app({"TESTING": True, "DATABASE_PATH": str(database_path)})
    with app.test_client() as database_client:
        response = database_client.get("/")

    assert response.status_code == 500
    assert b"Close the app and start it again" in response.data


def test_saved_records_are_available_after_reopening_the_app(tmp_path):
    database_path = str(tmp_path / "persistent.sqlite3")
    first_app = create_app({"TESTING": True, "DATABASE_PATH": database_path})
    with first_app.test_client() as first_client:
        add_customer(first_client, name="Returning Customer")
        customer_id = saved_customer_id(first_app)
        post_form(
            first_client,
            "/sales",
            {"customer_id": str(customer_id), "total_amount": "1200", "paid_now": "200"},
        )

    second_app = create_app({"TESTING": True, "DATABASE_PATH": database_path})
    with second_app.test_client() as second_client:
        response = second_client.get("/")

    assert response.status_code == 200
    assert b"Returning Customer" in response.data
    assert b"KES 1,000" in response.data


def test_dashboard_daily_totals_and_customer_search_data_are_correct(app, client):
    add_customer(client, name="Amina Dashboard Test", phone="0712345678")
    customer_id = saved_customer_id(app)
    post_form(
        client,
        "/sales",
        {
            "customer_id": str(customer_id),
            "total_amount": "6000",
            "paid_now": "2000",
            "note": "Test sale",
        },
    )
    post_form(
        client,
        "/payments",
        {"customer_id": str(customer_id), "amount": "500", "note": "Test payment"},
    )

    response = client.get("/")

    assert b'id="today-sales-total">KES 6,000' in response.data
    assert b'id="today-payments-total">KES 2,500' in response.data
    assert b'id="outstanding-total">KES 3,500' in response.data
    assert b'data-customer-search="amina dashboard test 0712345678 "' in response.data
    assert b'aria-label="Search customers by name, phone, or email"' in response.data
