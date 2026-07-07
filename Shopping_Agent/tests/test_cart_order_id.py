import tempfile
import unittest
from pathlib import Path

from backend import db


class CartOrderIdTests(unittest.TestCase):
    def test_add_to_cart_returns_and_persists_order_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test_catalog.db"
            conn = db.get_connection(str(db_path))
            project_root = Path(__file__).resolve().parents[1]
            db.init_db(conn, str(project_root / "data" / "products.csv"))

            success, message, order_id = db.add_to_cart(conn, user_id="guest", product_id=1, quantity=2)

            self.assertTrue(success)
            self.assertIsNotNone(order_id)
            self.assertTrue(order_id.startswith("ORD-"))
            self.assertIn("order ID", message.lower())

            row = conn.execute(
                "SELECT order_id, user_id, product_id, quantity, status FROM orders WHERE order_id = ?",
                (order_id,),
            ).fetchone()
            self.assertIsNotNone(row)
            self.assertEqual(row["user_id"], "guest")
            self.assertEqual(row["product_id"], 1)
            self.assertEqual(row["quantity"], 2)
            self.assertEqual(row["status"], "Processing")


if __name__ == "__main__":
    unittest.main()
