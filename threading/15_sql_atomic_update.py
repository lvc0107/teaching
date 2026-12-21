"""Use a conditional SQL update to safely sell the last item.

Two threads open independent SQLite connections and start together. The
single UPDATE succeeds only while stock is positive, and its rowcount tells
which buyer acquired the item. The order insert uses the same connection
transaction, so it commits with the stock decrement. SQLite serializes the
writes; the conditional predicate is the key correctness guard. A temporary
database is used so the example leaves no persistent data behind.

Each connection asks the database to check and decrement stock atomically:

    connection A: UPDATE ... WHERE stock > 0 -> rowcount 1 -> insert order A
    connection B: UPDATE ... WHERE stock > 0 -> rowcount 0 -> no order
                            |
                            +-- serialized database writes
    final state: stock=0, one order committed

The winner is nondeterministic. The SQL predicate and update are one
statement, so neither buyer can decrement a stale value observed earlier.
"""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier


def buy(path, buyer, start):
    with sqlite3.connect(path, timeout=10) as db:
        start.wait()
        cursor = db.execute(
            "UPDATE products SET stock = stock - 1 WHERE id = ? AND stock > 0",
            (123,),
        )
        if cursor.rowcount == 1:
            db.execute("INSERT INTO orders (buyer) VALUES (?)", (buyer,))
            return True  # Context manager commits before returning.
        return False


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        path = Path(directory) / "demo.db"
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, "
                       "stock INTEGER NOT NULL CHECK (stock >= 0))")
            db.execute("CREATE TABLE orders (buyer INTEGER PRIMARY KEY)")
            db.execute("INSERT INTO products VALUES (123, 1)")
        start = Barrier(2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(buy, path, i, start) for i in (1, 2)]
            results = [f.result() for f in futures]
        with sqlite3.connect(path) as db:
            stock = db.execute("SELECT stock FROM products").fetchone()[0]
            sales = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        print(f"Results: {results} | stock: {stock} | orders: {sales}")
        assert sum(results) == sales == 1 and stock == 0
