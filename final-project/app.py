import os
import sqlite3
from flask import Flask, render_template, request, flash, redirect

app = Flask(__name__)
app.secret_key = os.environ.get("RESTOSIM_SECRET", "dev-secret-key")

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")
_db_ready = False


def get_db():
    """Open a new database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and seed minimal data."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(orders)")
    columns = [row["name"] for row in cursor.fetchall()]
    if "user_id" in columns:
        cursor.execute("DROP TABLE IF EXISTS order_items")
        cursor.execute("DROP TABLE IF EXISTS orders")

    cursor.executescript(
        """
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            available INTEGER NOT NULL DEFAULT 1,
            stock INTEGER NOT NULL DEFAULT 10
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_number INTEGER,
            status TEXT NOT NULL DEFAULT 'pending',
            total REAL NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now')),
            is_takeout INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (item_id) REFERENCES menu_items(id)
        );
        """
    )

    # Seed menu items if empty
    cursor.execute("SELECT COUNT(*) AS count FROM menu_items")
    if cursor.fetchone()["count"] == 0:
        cursor.executemany(
            """
            INSERT INTO menu_items (item_name, price, category, available, stock)
            VALUES (?, ?, ?, 1, ?)
            """,
            [
                ("Classic Burger", 8.5, "Entree", 15),
                ("House Salad", 6.0, "Starter", 20),
                ("Margherita Pizza", 10.0, "Entree", 12),
                ("Iced Tea", 2.5, "Drink", 30),
            ],
        )

    # Seed sample orders if empty
    cursor.execute("SELECT COUNT(*) AS count FROM orders")
    if cursor.fetchone()["count"] == 0:
        cursor.execute(
            """
            INSERT INTO orders (table_number, status, total, is_takeout)
            VALUES (?, ?, ?, ?)
            """,
            (4, "pending", 18.5, 0),
        )
        dine_in_id = cursor.lastrowid
        cursor.execute(
            """
            INSERT INTO orders (table_number, status, total, is_takeout)
            VALUES (?, ?, ?, ?)
            """,
            (None, "cooking", 12.5, 1),
        )
        takeout_id = cursor.lastrowid

        cursor.execute(
            "SELECT id FROM menu_items WHERE item_name = ?",
            ("Classic Burger",),
        )
        burger_id = cursor.fetchone()
        cursor.execute(
            "SELECT id FROM menu_items WHERE item_name = ?",
            ("Iced Tea",),
        )
        tea_id = cursor.fetchone()

        if burger_id and tea_id:
            cursor.executemany(
                """
                INSERT INTO order_items (order_id, item_id, quantity)
                VALUES (?, ?, ?)
                """,
                [
                    (dine_in_id, burger_id["id"], 2),
                    (dine_in_id, tea_id["id"], 1),
                    (takeout_id, burger_id["id"], 1),
                ],
            )

    conn.commit()
    conn.close()


@app.before_request
def startup():
    """Initialize the database once before handling requests."""
    global _db_ready
    if not _db_ready:
        init_db()
        _db_ready = True


@app.route("/")
def index():
    """Landing page for the simulation."""
    return render_template("index.html")


@app.route("/menu", methods=["GET", "POST"])
def menu():
    """Show menu and allow admins to add items."""
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        item_name = request.form.get("item_name")
        price = request.form.get("price")
        category = request.form.get("category")
        stock = request.form.get("stock", type=int)

        if not item_name or not price or not category:
            flash("All fields are required.")
        else:
            cursor.execute(
                """
                INSERT INTO menu_items (item_name, price, category, stock)
                VALUES (?, ?, ?, ?)
                """,
                (item_name, float(price), category, stock or 0),
            )
            conn.commit()
            flash("Menu item added.")

    cursor.execute("SELECT * FROM menu_items")
    items = cursor.fetchall()
    conn.close()

    return render_template("menu.html", items=items)


@app.route("/orders/add", methods=["POST"])
def add_order():
    """Create a new order for a single menu item."""
    item_id = request.form.get("item_id", type=int)
    quantity = request.form.get("quantity", type=int)
    table_number = request.form.get("table_number", type=int)
    is_takeout = 1 if request.form.get("is_takeout") == "on" else 0

    if not item_id or not quantity or quantity <= 0:
        flash("Select an item and enter a valid quantity.")
        return redirect("/menu")

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM menu_items WHERE id = ?", (item_id,))
    item = cursor.fetchone()
    if item is None or item["available"] == 0:
        conn.close()
        flash("Item is not available.")
        return redirect("/menu")

    if item["stock"] < quantity:
        conn.close()
        flash("Not enough stock for that order.")
        return redirect("/menu")

    total = item["price"] * quantity
    cursor.execute(
        """
        INSERT INTO orders (table_number, status, total, is_takeout)
        VALUES (?, 'pending', ?, ?)
        """,
        (None if is_takeout else table_number, total, is_takeout),
    )
    order_id = cursor.lastrowid
    cursor.execute(
        """
        INSERT INTO order_items (order_id, item_id, quantity)
        VALUES (?, ?, ?)
        """,
        (order_id, item_id, quantity),
    )
    cursor.execute(
        "UPDATE menu_items SET stock = stock - ? WHERE id = ?",
        (quantity, item_id),
    )
    conn.commit()
    conn.close()

    flash("Order created.")
    return redirect("/orders")


@app.route("/cart")
def cart():
    """Placeholder cart view."""
    return render_template("cart.html")


@app.route("/orders")
def orders():
    """Customer order history and status."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders ORDER BY created_at DESC")
    orders_data = cursor.fetchall()
    conn.close()
    return render_template("orders.html", orders=orders_data)


@app.route("/kitchen")
def kitchen():
    """Kitchen queue view."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders ORDER BY created_at DESC")
    orders_data = cursor.fetchall()
    conn.close()
    return render_template("kitchen.html", orders=orders_data)


@app.route("/orders/<int:order_id>/delete", methods=["POST"])
def delete_order(order_id):
    """Remove an order and restock items."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT item_id, quantity FROM order_items WHERE order_id = ?",
        (order_id,),
    )
    items = cursor.fetchall()
    for item in items:
        cursor.execute(
            "UPDATE menu_items SET stock = stock + ? WHERE id = ?",
            (item["quantity"], item["item_id"]),
        )

    cursor.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
    cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()

    flash("Order removed.")
    return redirect("/orders")


if __name__ == "__main__":
    app.run(debug=True)
