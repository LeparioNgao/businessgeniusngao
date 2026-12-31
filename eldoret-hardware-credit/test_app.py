from pathlib import Path

import pytest

import app as app_module
from app import app


def test_home_returns_html():
    with app.test_client() as client:
        response = client.get("/")
        assert response.status_code == 200
        assert b"Eldoret Hardware" in response.data
        assert b"customer" in response.data


def test_known_customer_balance():
    with app.test_client() as client:
        response = client.get("/api/balance?customer=John%20Kamau")
        assert response.status_code == 200
        assert response.json["balance"] == 12500
        assert response.json["email"] == ""
        assert response.json["currency"] == "KES"


@pytest.mark.parametrize(
    ("customer", "expected_balance"),
    [
        ("John Kamau", 12500),
        ("Mary Wanjiku", 8750),
        ("David Otieno", 24000),
        ("Grace Mwikali", 5600),
        ("Samuel Kiptoo", 15800),
    ],
)
def test_all_sample_customer_balances(customer, expected_balance):
    with app.test_client() as client:
        response = client.get("/api/balance", query_string={"customer": customer})

    assert response.status_code == 200
    assert response.json["balance"] == expected_balance
    assert response.json["email"] == ""
    assert response.json["currency"] == "KES"


def test_balance_lookup_returns_recorded_email(monkeypatch, tmp_path):
    csv_path = tmp_path / "balances.csv"
    csv_path.write_text(
        "customer,balance,email\nTest Customer,500,test@example.com\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(app_module, "DATA_FILE", str(csv_path))
    monkeypatch.setattr(app_module, "CUSTOMER_BALANCES", app_module.load_customer_balances())

    with app.test_client() as client:
        response = client.get("/api/balance", query_string={"customer": "Test Customer"})

    assert response.status_code == 200
    assert response.json["email"] == "test@example.com"


def test_invalid_customer_email_is_rejected(monkeypatch, tmp_path):
    csv_path = tmp_path / "bad_email.csv"
    csv_path.write_text(
        "customer,balance,email\nTest Customer,500,not-an-email\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(app_module, "DATA_FILE", str(csv_path))

    with pytest.raises(ValueError, match="email address is invalid"):
        app_module.load_customer_balances()


def test_punctuated_customer_name_uses_same_normalization_as_search(monkeypatch, tmp_path):
    csv_path = tmp_path / "balances.csv"
    csv_path.write_text(
        "customer,balance\nO'Connor Hardware,2500\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(app_module, "DATA_FILE", str(csv_path))
    monkeypatch.setattr(app_module, "CUSTOMER_BALANCES", app_module.load_customer_balances())

    with app.test_client() as client:
        response = client.get("/api/balance", query_string={"customer": "O'Connor Hardware"})

    assert response.status_code == 200
    assert response.json["balance"] == 2500


def test_duplicate_customer_names_after_normalization_are_rejected(monkeypatch, tmp_path):
    csv_path = tmp_path / "duplicates.csv"
    csv_path.write_text(
        "customer,balance\nO'Connor,100\nOConnor,200\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(app_module, "DATA_FILE", str(csv_path))

    with pytest.raises(ValueError, match="Duplicate customer"):
        app_module.load_customer_balances()


def test_missing_balance_file_returns_friendly_error(monkeypatch, tmp_path):
    monkeypatch.setattr(app_module, "DATA_FILE", str(tmp_path / "missing.csv"))

    with pytest.raises(ValueError, match="Could not find the customer balance file"):
        app_module.load_customer_balances()


def test_negative_balance_is_rejected(monkeypatch, tmp_path):
    csv_path = tmp_path / "negative.csv"
    csv_path.write_text("customer,balance\nTest Customer,-1\n", encoding="utf-8")
    monkeypatch.setattr(app_module, "DATA_FILE", str(csv_path))

    with pytest.raises(ValueError, match="cannot be negative"):
        app_module.load_customer_balances()


def test_startup_error_is_visible_in_browser_and_api(monkeypatch):
    monkeypatch.setattr(app_module, "STARTUP_ERROR", "Could not load customer records.")

    with app.test_client() as client:
        page = client.get("/")
        lookup = client.get("/api/balance", query_string={"customer": "John Kamau"})

    assert page.status_code == 200
    assert b"Could not load customer records." in page.data
    assert lookup.status_code == 500
    assert lookup.json["error"] == "Could not load customer records."


def test_missing_customer_returns_404():
    with app.test_client() as client:
        response = client.get("/api/balance?customer=Unknown")
        assert response.status_code == 404
        assert "not found" in response.json["error"].lower()


def test_missing_query_returns_400():
    with app.test_client() as client:
        response = client.get("/api/balance")
        assert response.status_code == 400
        assert "required" in response.json["error"].lower()


def test_empty_customer_name():
    with app.test_client() as client:
        response = client.get("/api/balance?customer=")
        assert response.status_code == 400
        assert "required" in response.json["error"].lower()


def test_whitespace_customer_name():
    with app.test_client() as client:
        response = client.get("/api/balance?customer=   ")
        assert response.status_code == 400
        assert "required" in response.json["error"].lower()


def test_long_customer_name():
    long_name = "a" * 256
    with app.test_client() as client:
        response = client.get(f"/api/balance?customer={long_name}")
        assert response.status_code == 400
        assert "too long" in response.json["error"].lower()


def test_special_character_customer_name():
    with app.test_client() as client:
        response = client.get("/api/balance?customer=John%20Kamau%21")
        assert response.status_code == 200
        assert response.json["balance"] == 12500
        assert response.json["currency"] == "KES"


def test_repeated_calls():
    with app.test_client() as client:
        for _ in range(5):
            response = client.get("/api/balance?customer=John%20Kamau")
            assert response.status_code == 200
            assert response.json["balance"] == 12500
            assert response.json["currency"] == "KES"


def test_retry_behavior():
    with app.test_client() as client:
        response = client.get("/api/balance?customer=John%20Kamau")
        assert response.status_code == 200
        assert response.json["balance"] == 12500
        assert response.json["currency"] == "KES"

        # Simulate a server error on the first try
        app_module.simulate_server_error = True
        response = client.get("/api/balance?customer=John%20Kamau")
        assert response.status_code == 500

        # Disable server error simulation
        app_module.simulate_server_error = False
        response = client.get("/api/balance?customer=John%20Kamau")
        assert response.status_code == 200
        assert response.json["balance"] == 12500
        assert response.json["currency"] == "KES"


def test_whitespace_input_returns_400():
    with app.test_client() as client:
        response = client.get("/api/balance?customer=%20%20%20")

    assert response.status_code == 400
    assert "required" in response.json["error"].lower()


def test_very_long_input_returns_clean_error():
    with app.test_client() as client:
        response = client.get("/api/balance", query_string={"customer": "x" * 5000})

    assert response.status_code == 400
    assert "100 characters" in response.json["error"]


def test_special_characters_return_not_found_without_crashing():
    with app.test_client() as client:
        response = client.get("/api/balance", query_string={"customer": "<>&{}[]"})

    assert response.status_code == 404
    assert "not found" in response.json["error"].lower()


def test_repeated_known_customer_calls_are_consistent():
    with app.test_client() as client:
        responses = [client.get("/api/balance?customer=John%20Kamau") for _ in range(10)]

    assert all(response.status_code == 200 for response in responses)
    assert len({response.json["balance"] for response in responses}) == 1


def test_csv_reader_retries_transient_file_errors(monkeypatch, tmp_path):
    csv_path = tmp_path / "balances.csv"
    csv_path.write_text("customer,balance\nTest Customer,500\n", encoding="utf-8")
    monkeypatch.setattr(app_module, "DATA_FILE", str(csv_path))

    real_open = Path.open
    attempts = {"count": 0}
    sleep_calls = []

    def flaky_open(path, *args, **kwargs):
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise OSError("temporary file lock")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", flaky_open)
    monkeypatch.setattr(app_module.time, "sleep", sleep_calls.append)

    balances = app_module.load_customer_balances()

    assert balances["test customer"] == {"balance": 500, "email": ""}
    assert attempts["count"] == 3
    assert sleep_calls == [1, 2]


def test_malformed_csv_headers_return_friendly_error(monkeypatch, tmp_path):
    csv_path = tmp_path / "bad.csv"
    csv_path.write_text("name,amount\nJohn,100\n", encoding="utf-8")
    monkeypatch.setattr(app_module, "DATA_FILE", str(csv_path))

    with pytest.raises(ValueError) as error:
        app_module.load_customer_balances()

    assert "customer" in str(error.value).lower()
