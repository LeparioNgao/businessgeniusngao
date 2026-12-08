import unittest

from app import app, egg_records


class EggApiTest(unittest.TestCase):
    def setUp(self):
        egg_records.clear()
        self.client = app.test_client()

    def tearDown(self):
        egg_records.clear()

    def test_post_and_get_records_with_running_total(self):
        records = [
            {"shed": "Shed A", "date": "2026-12-07", "count": 120},
            {"shed": "Shed B", "date": "2026-12-07", "count": 95},
            {"shed": "Shed A", "date": "2026-12-08", "count": 130},
            {"shed": "Shed C", "date": "2026-12-08", "count": 110},
        ]

        for record in records:
            response = self.client.post("/api/eggs", json=record)
            self.assertEqual(response.status_code, 201)

        response = self.client.get("/api/eggs")
        body = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(body["records"]), 4)
        self.assertEqual(body["running_total"], 455)

    def test_post_requires_valid_fields(self):
        response = self.client.post("/api/eggs", json={
            "shed": "",
            "date": "not-a-date",
            "count": -1,
        })
        self.assertEqual(response.status_code, 400)

    def test_get_starts_with_zero_total(self):
        response = self.client.get("/api/eggs")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"records": [], "running_total": 0})


if __name__ == "__main__":
    unittest.main()
