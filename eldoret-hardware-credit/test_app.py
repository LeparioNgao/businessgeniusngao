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
        assert response.json["currency"] == "KES"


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
