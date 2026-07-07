import sqlite3

DATABASE = "shopping.db"


def connection():
    return sqlite3.connect(DATABASE)


def initialize_database():
    conn = connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS purchases(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product TEXT,
        website TEXT,
        price REAL,
        purchase_date TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS memory(
        memory_key TEXT PRIMARY KEY,
        memory_value TEXT
    )
    """)

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM purchases")

    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            """
            INSERT INTO purchases
            (product, website, price, purchase_date)
            VALUES (?, ?, ?, ?)
            """,
            [
                ("Samsung S24", "Amazon", 58999, "2026-01-15"),
                ("AirPods Pro", "Flipkart", 19999, "2026-03-12"),
            ],
        )

        conn.commit()

    conn.close()


def purchased(product: str):
    conn = connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT product, website, price, purchase_date
        FROM purchases
        WHERE LOWER(product)=LOWER(?)
        """,
        (product,),
    )

    row = cursor.fetchone()

    conn.close()

    return row


if __name__ == "__main__":
    initialize_database()
    print("Database Ready")