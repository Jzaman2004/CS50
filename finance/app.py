import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")

# Ensure transactions table exists for buys/sells
db.execute(
    """
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        symbol TEXT NOT NULL,
        shares INTEGER NOT NULL,
        price NUMERIC NOT NULL,
        transacted_at TEXT NOT NULL DEFAULT (datetime('now')),
        type TEXT NOT NULL CHECK (type IN ('BUY', 'SELL'))
    )
    """
)
db.execute(
    "CREATE INDEX IF NOT EXISTS idx_transactions_user ON transactions(user_id)"
)
db.execute(
    "CREATE INDEX IF NOT EXISTS idx_transactions_user_symbol ON transactions(user_id, symbol)"
)


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    user_id = session["user_id"]
    cash_rows = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
    cash = cash_rows[0]["cash"] if cash_rows else 0

    holdings = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING SUM(shares) > 0
        """,
        user_id,
    )

    portfolio = []
    total_stocks = 0
    for holding in holdings:
        quote = lookup(holding["symbol"])
        if quote is None:
            continue
        total = quote["price"] * holding["shares"]
        total_stocks += total
        portfolio.append(
            {
                "symbol": quote["symbol"],
                "name": quote["name"],
                "shares": holding["shares"],
                "price": quote["price"],
                "total": total,
            }
        )

    grand_total = total_stocks + cash
    return render_template(
        "index.html",
        portfolio=portfolio,
        cash=cash,
        total=grand_total,
    )


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":
        symbol = request.form.get("symbol")
        shares_str = request.form.get("shares")

        if not symbol:
            return apology("must provide symbol", 400)

        quote = lookup(symbol)
        if quote is None:
            return apology("invalid symbol", 400)

        if not shares_str or not shares_str.isdigit():
            return apology("shares must be a positive integer", 400)

        shares = int(shares_str)
        if shares <= 0:
            return apology("shares must be a positive integer", 400)

        user_id = session["user_id"]
        cash_rows = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
        cash = cash_rows[0]["cash"] if cash_rows else 0

        cost = quote["price"] * shares
        if cash < cost:
            return apology("can't afford", 400)

        db.execute("UPDATE users SET cash = cash - ? WHERE id = ?", cost, user_id)
        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price, type)
            VALUES (?, ?, ?, ?, 'BUY')
            """,
            user_id,
            quote["symbol"],
            shares,
            quote["price"],
        )
        flash("Bought!")
        return redirect("/")

    return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    user_id = session["user_id"]
    rows = db.execute(
        """
        SELECT symbol, shares, price, type, transacted_at
        FROM transactions
        WHERE user_id = ?
        ORDER BY transacted_at DESC, id DESC
        """,
        user_id,
    )
    return render_template("history.html", rows=rows)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "POST":
        symbol = request.form.get("symbol")
        if not symbol:
            return apology("must provide symbol", 400)

        quote = lookup(symbol)
        if quote is None:
            return apology("invalid symbol", 400)

        return render_template("quoted.html", quote=quote)

    return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("must provide username", 400)
        if not password:
            return apology("must provide password", 400)
        if password != confirmation:
            return apology("passwords must match", 400)

        try:
            user_id = db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username,
                generate_password_hash(password),
            )
        except ValueError:
            return apology("username already exists", 400)

        session["user_id"] = user_id
        flash("Registered!")
        return redirect("/")

    return render_template("register.html")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    user_id = session["user_id"]

    holdings = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING SUM(shares) > 0
        """,
        user_id,
    )

    if request.method == "POST":
        symbol = request.form.get("symbol")
        shares_str = request.form.get("shares")

        if not symbol:
            return apology("must select symbol", 400)

        if not shares_str or not shares_str.isdigit():
            return apology("shares must be a positive integer", 400)

        shares = int(shares_str)
        if shares <= 0:
            return apology("shares must be a positive integer", 400)

        owned_rows = db.execute(
            """
            SELECT SUM(shares) AS shares
            FROM transactions
            WHERE user_id = ? AND symbol = ?
            """,
            user_id,
            symbol,
        )
        owned = owned_rows[0]["shares"] if owned_rows else 0
        if owned is None or owned < shares:
            return apology("too many shares", 400)

        quote = lookup(symbol)
        if quote is None:
            return apology("invalid symbol", 400)

        proceeds = quote["price"] * shares
        db.execute("UPDATE users SET cash = cash + ? WHERE id = ?", proceeds, user_id)
        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price, type)
            VALUES (?, ?, ?, ?, 'SELL')
            """,
            user_id,
            quote["symbol"],
            -shares,
            quote["price"],
        )
        flash("Sold!")
        return redirect("/")

    return render_template("sell.html", holdings=holdings)


@app.route("/add", methods=["GET", "POST"])
@login_required
def add_cash():
    """Add cash to a user's account (personal touch)."""
    if request.method == "POST":
        amount_str = request.form.get("amount")
        try:
            amount = float(amount_str)
        except (TypeError, ValueError):
            return apology("amount must be a number", 400)

        if amount <= 0:
            return apology("amount must be positive", 400)

        user_id = session["user_id"]
        db.execute("UPDATE users SET cash = cash + ? WHERE id = ?", amount, user_id)
        flash("Cash added!")
        return redirect("/")

    return render_template("add.html")
