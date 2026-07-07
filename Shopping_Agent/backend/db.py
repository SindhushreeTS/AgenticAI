import csv
import sqlite3
import uuid
from pathlib import Path
from typing import Any, Optional


def get_connection(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection, csv_path: str) -> None:
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            rating REAL NOT NULL,
            reviews_count INTEGER NOT NULL,
            discount_pct REAL NOT NULL,
            offer_text TEXT,
            stock INTEGER NOT NULL,
            description TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS cart_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT NOT NULL,
            tracking_note TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
        """
    )

    conn.commit()

    cur.execute("SELECT COUNT(*) AS cnt FROM products")
    if cur.fetchone()["cnt"] == 0:
        load_products_from_csv(conn, csv_path)

    cur.execute("SELECT COUNT(*) AS cnt FROM orders")
    if cur.fetchone()["cnt"] == 0:
        cur.executemany(
            """
            INSERT INTO orders (order_id, user_id, product_id, quantity, status, tracking_note)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                ("ORD-1001", "guest", 1, 1, "Shipped", "Package left the sorting facility"),
                ("ORD-1002", "guest", 8, 1, "Out for delivery", "Expected by end of day"),
                ("ORD-1003", "u1", 10, 2, "Processing", "Payment confirmed, preparing shipment"),
            ],
        )
        conn.commit()


def load_products_from_csv(conn: sqlite3.Connection, csv_path: str) -> None:
    csv_file = Path(csv_path)
    if not csv_file.exists():
        raise FileNotFoundError(f"Product CSV not found: {csv_path}")

    with csv_file.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append(
                (
                    int(row["id"]),
                    row["name"],
                    row["category"],
                    float(row["price"]),
                    float(row["rating"]),
                    int(row["reviews_count"]),
                    float(row["discount_pct"]),
                    row["offer_text"],
                    int(row["stock"]),
                    row["description"],
                )
            )

    conn.executemany(
        """
        INSERT INTO products (
            id, name, category, price, rating, reviews_count,
            discount_pct, offer_text, stock, description
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()


def search_products(
    conn: sqlite3.Connection,
    query: Optional[str] = None,
    budget: Optional[float] = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM products WHERE stock > 0"
    params: list[Any] = []

    if query:
        sql += " AND (LOWER(name) LIKE ? OR LOWER(category) LIKE ? OR LOWER(description) LIKE ?)"
        like = f"%{query.lower()}%"
        params.extend([like, like, like])

    if budget is not None:
        sql += " AND price <= ?"
        params.append(budget)

    sql += " ORDER BY rating DESC, discount_pct DESC LIMIT ?"
    params.append(limit)

    cur = conn.execute(sql, params)
    return [dict(r) for r in cur.fetchall()]


def get_products_by_ids(conn: sqlite3.Connection, product_ids: list[int]) -> list[dict[str, Any]]:
    if not product_ids:
        return []

    placeholders = ",".join(["?" for _ in product_ids])
    cur = conn.execute(f"SELECT * FROM products WHERE id IN ({placeholders})", product_ids)
    return [dict(r) for r in cur.fetchall()]


def add_to_cart(conn: sqlite3.Connection, user_id: str, product_id: int, quantity: int) -> tuple[bool, str, str]:
    cur = conn.execute("SELECT stock, name FROM products WHERE id = ?", (product_id,))
    row = cur.fetchone()
    if not row:
        return False, "Product not found.", ""

    if quantity > row["stock"]:
        return False, f"Only {row['stock']} item(s) available in stock.", ""

    conn.execute(
        "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)",
        (user_id, product_id, quantity),
    )

    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    conn.execute(
        "INSERT INTO orders (order_id, user_id, product_id, quantity, status, tracking_note) VALUES (?, ?, ?, ?, ?, ?)",
        (order_id, user_id, product_id, quantity, "Processing", "Payment confirmed, preparing shipment"),
    )
    conn.commit()
    return True, f"Added {quantity} x {row['name']} to cart. Order ID: {order_id}", order_id


def get_cart(conn: sqlite3.Connection, user_id: str) -> list[dict[str, Any]]:
    cur = conn.execute(
        """
        SELECT c.id, c.user_id, c.product_id, c.quantity, p.name, p.price,
               (c.quantity * p.price) AS line_total
        FROM cart_items c
        JOIN products p ON p.id = c.product_id
        WHERE c.user_id = ?
        ORDER BY c.id DESC
        """,
        (user_id,),
    )
    return [dict(r) for r in cur.fetchall()]


def get_order_status(conn: sqlite3.Connection, order_id: str, user_id: Optional[str] = None) -> Optional[dict[str, Any]]:
    if user_id:
        cur = conn.execute(
            """
            SELECT o.order_id, o.user_id, o.product_id, o.quantity, o.status,
                   o.tracking_note, o.updated_at, p.name AS product_name
            FROM orders o
            JOIN products p ON p.id = o.product_id
            WHERE o.order_id = ? AND o.user_id = ?
            """,
            (order_id, user_id),
        )
    else:
        cur = conn.execute(
            """
            SELECT o.order_id, o.user_id, o.product_id, o.quantity, o.status,
                   o.tracking_note, o.updated_at, p.name AS product_name
            FROM orders o
            JOIN products p ON p.id = o.product_id
            WHERE o.order_id = ?
            """,
            (order_id,),
        )

    row = cur.fetchone()
    return dict(row) if row else None
