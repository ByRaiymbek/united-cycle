import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

# Use an isolated temporary SQLite database for tests
TMP_DB = Path(tempfile.gettempdir()) / "ucc_test_portfolio.db"
os.environ["UCC_DB_PATH"] = str(TMP_DB)

from backend.app import db  # noqa: E402
from backend.app.main import app  # noqa: E402


class TestUCCPortfolioAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if TMP_DB.exists():
            TMP_DB.unlink()
        db.init_db()
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        if TMP_DB.exists():
            TMP_DB.unlink()

    def test_health(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "ok")

    def test_products_and_filter(self):
        res = self.client.get("/api/products")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json()), 3)

        mtb = self.client.get("/api/products?category=mountain")
        self.assertEqual(mtb.status_code, 200)
        self.assertEqual(mtb.json()[0]["slug"], "sonic-2")

        detail = self.client.get("/api/products/shockwave-pro-105")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["price_eur"], 1999.0)

    def test_search(self):
        res = self.client.get("/api/search?q=Sonic")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(len(body["products"]), 1)
        self.assertEqual(body["products"][0]["name"], "Sonic 2")

    def test_enquiry_persistence(self):
        payload = {
            "topic": "Product advice / dealer enquiry",
            "name": "Alex Rider",
            "email": "alex@example.com",
            "city_country": "Munich, Germany",
            "message": "I am interested in the Sonic 2 in 51cm.",
        }
        res = self.client.post("/api/enquiries", json=payload)
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertTrue(data["reference"].startswith("UCC-ENQ-"))

        listing = self.client.get("/api/enquiries")
        self.assertEqual(listing.status_code, 200)
        self.assertGreaterEqual(len(listing.json()), 1)

    def test_order_checkout_flow(self):
        payload = {
            "full_name": "Alex Rider",
            "email": "alex@example.com",
            "delivery_method": "Dealer collection",
            "dealer_hub": "Munich (HQ)",
            "items": [
                {
                    "product_slug": "sonic-2",
                    "product_name": "Sonic 2",
                    "color": "Red",
                    "size": "51cm",
                    "quantity": 1,
                    "unit_price_eur": 649.0,
                }
            ],
        }
        res = self.client.post("/api/orders", json=payload)
        self.assertEqual(res.status_code, 201)
        order = res.json()
        self.assertEqual(order["total_eur"], 649.0)
        self.assertTrue(order["reference"].startswith("UCC-PREVIEW-"))

        fetched = self.client.get(f"/api/orders/{order['reference']}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["full_name"], "Alex Rider")


if __name__ == "__main__":
    unittest.main()
