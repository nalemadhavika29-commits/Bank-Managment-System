from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
@app.before_request
def require_login():
    allowed_routes = ["login", "signup", "static"]

    if request.endpoint not in allowed_routes:
        if "user_id" not in session:
            return redirect(url_for("login"))
app.secret_key = "mybank_demo_secret_key"

DATABASE = "bank.db"


# Database Connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create Database and Tables
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY,
            holder_name TEXT NOT NULL,
            account_type TEXT NOT NULL,
            balance INTEGER NOT NULL
        )
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    )
     """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL,
            amount INTEGER NOT NULL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS user_accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        account_id INTEGER NOT NULL,
        UNIQUE(user_id, account_id)
    )
""")
    conn.execute("""
        INSERT OR IGNORE INTO accounts
        (id, holder_name, account_type, balance)
        VALUES (1, 'Demo User', 'Savings Account', 25000)
    """)
    conn.execute("""
    INSERT OR IGNORE INTO accounts
    (id, holder_name, account_type, balance)
    VALUES (2, 'Rahul Patil', 'Savings Account', 10000)
""")

    conn.commit()
    conn.close()


# Dashboard
@app.route("/")
def home():
    user_id = session["user_id"]

    conn = get_db_connection()

    accounts = conn.execute("""
        SELECT accounts.*
        FROM accounts
        JOIN user_accounts
        ON accounts.id = user_accounts.account_id
        WHERE user_accounts.user_id = ?
        ORDER BY accounts.id
    """, (user_id,)).fetchall()

    if not accounts:
        conn.close()
        return "No account found for this user."

    account_id = session.get("account_id")

    account = next(
        (acc for acc in accounts if acc["id"] == account_id),
        accounts[0]
    )

    session["account_id"] = account["id"]

    second_account = accounts[1] if len(accounts) > 1 else None

    search_query = request.args.get("search", "").strip()
    filter_type = request.args.get("filter", "").strip()

    transactions = conn.execute("""
        SELECT transaction_type, amount, date
        FROM transactions
        WHERE account_id = ?
        AND transaction_type LIKE ?
        AND transaction_type LIKE ?
        ORDER BY id DESC
    """, (
        account["id"],
        f"%{search_query}%",
        f"%{filter_type}%"
    )).fetchall()

    conn.close()

    message = session.pop("message", "")

    return render_template(
        "index.html",
        balance=account["balance"],
        message=message,
        transactions=transactions,
        second_account=second_account,
        account=account,
        accounts=accounts,
        search_query=search_query
    )
#switch accoun
@app.route("/switch_account", methods=["POST"])
def switch_account():
    account_id = request.form.get("account_id", type=int)
    user_id = session["user_id"]

    conn = get_db_connection()

    account = conn.execute("""
        SELECT accounts.id
        FROM accounts
        JOIN user_accounts
        ON accounts.id = user_accounts.account_id
        WHERE accounts.id = ?
        AND user_accounts.user_id = ?
    """, (account_id, user_id)).fetchone()

    conn.close()

    if account is None:
        session["message"] = "Account not found!"
        return redirect(url_for("home"))

    session["account_id"] = account_id
    session["message"] = "Account switched successfully!"

    return redirect(url_for("home"))

# Deposit Money
@app.route("/deposit", methods=["POST"])
def deposit():
    amount = request.form.get("amount", type=int)
    account_id = session.get("account_id")
    user_id = session["user_id"]

    if amount is None or amount <= 0:
        session["message"] = "Enter a valid amount."
        return redirect(url_for("home"))

    conn = get_db_connection()

    account = conn.execute("""
        SELECT accounts.id
        FROM accounts
        JOIN user_accounts
        ON accounts.id = user_accounts.account_id
        WHERE accounts.id = ?
        AND user_accounts.user_id = ?
    """, (account_id, user_id)).fetchone()

    if account is None:
        conn.close()
        session["message"] = "Unauthorized account!"
        return redirect(url_for("home"))

    conn.execute("""
        UPDATE accounts
        SET balance = balance + ?
        WHERE id = ?
    """, (amount, account_id))

    conn.execute("""
        INSERT INTO transactions
        (account_id, transaction_type, amount)
        VALUES (?, 'Deposit', ?)
    """, (account_id, amount))

    conn.commit()
    conn.close()

    session["message"] = f"₹{amount} deposited successfully!"
    return redirect(url_for("home"))
# Withdraw Money
@app.route("/withdraw", methods=["POST"])
def withdraw():
    amount = request.form.get("amount", type=int)
    account_id = session.get("account_id")
    user_id = session["user_id"]

    if amount is None or amount <= 0:
        session["message"] = "Enter a valid amount."
        return redirect(url_for("home"))

    conn = get_db_connection()

    account = conn.execute("""
        SELECT accounts.balance
        FROM accounts
        JOIN user_accounts
        ON accounts.id = user_accounts.account_id
        WHERE accounts.id = ?
        AND user_accounts.user_id = ?
    """, (account_id, user_id)).fetchone()

    if account is None:
        conn.close()
        session["message"] = "Unauthorized account!"
        return redirect(url_for("home"))

    if amount > account["balance"]:
        conn.close()
        session["message"] = "Insufficient balance!"
        return redirect(url_for("home"))

    conn.execute("""
        UPDATE accounts
        SET balance = balance - ?
        WHERE id = ?
    """, (amount, account_id))

    conn.execute("""
        INSERT INTO transactions
        (account_id, transaction_type, amount)
        VALUES (?, 'Withdraw', ?)
    """, (account_id, amount))

    conn.commit()
    conn.close()

    session["message"] = f"₹{amount} withdrawn successfully!"
    return redirect(url_for("home"))
#transter 
@app.route("/transfer", methods=["POST"])
def transfer():
    amount = request.form.get("amount", type=int)
    receiver_id = request.form.get("receiver_id", type=int)
    sender_id = session.get("account_id")
    user_id = session["user_id"]

    if amount is None or amount <= 0:
        session["message"] = "Enter a valid amount."
        return redirect(url_for("home"))

    if receiver_id is None or receiver_id == sender_id:
        session["message"] = "Select a different receiver account."
        return redirect(url_for("home"))

    conn = get_db_connection()

    sender = conn.execute("""
        SELECT accounts.balance
        FROM accounts
        JOIN user_accounts
        ON accounts.id = user_accounts.account_id
        WHERE accounts.id = ?
        AND user_accounts.user_id = ?
    """, (sender_id, user_id)).fetchone()

    receiver = conn.execute("""
        SELECT accounts.id
        FROM accounts
        JOIN user_accounts
        ON accounts.id = user_accounts.account_id
        WHERE accounts.id = ?
        AND user_accounts.user_id = ?
    """, (receiver_id, user_id)).fetchone()

    if sender is None or receiver is None:
        conn.close()
        session["message"] = "Unauthorized account!"
        return redirect(url_for("home"))

    if amount > sender["balance"]:
        conn.close()
        session["message"] = "Insufficient balance!"
        return redirect(url_for("home"))

    conn.execute("""
        UPDATE accounts
        SET balance = balance - ?
        WHERE id = ?
    """, (amount, sender_id))

    conn.execute("""
        UPDATE accounts
        SET balance = balance + ?
        WHERE id = ?
    """, (amount, receiver_id))

    conn.execute("""
        INSERT INTO transactions
        (account_id, transaction_type, amount)
        VALUES (?, 'Transfer Sent', ?)
    """, (sender_id, amount))

    conn.execute("""
        INSERT INTO transactions
        (account_id, transaction_type, amount)
        VALUES (?, 'Transfer Received', ?)
    """, (receiver_id, amount))

    conn.commit()
    conn.close()

    session["message"] = "Transfer successful!"
    return redirect(url_for("home"))
#registration process
@app.route("/register", methods=["POST"])
def register():
    holder_name = request.form.get("holder_name", "").strip()
    account_type = request.form.get("account_type", "").strip()
    user_id = session["user_id"]

    if not holder_name or account_type not in [
        "Savings Account", "Current Account"
    ]:
        session["message"] = "Please enter valid account details."
        return redirect(url_for("home"))

    conn = get_db_connection()

    cursor = conn.execute("""
        INSERT INTO accounts
        (holder_name, account_type, balance)
        VALUES (?, ?, ?)
    """, (holder_name, account_type, 0))

    new_account_id = cursor.lastrowid

    conn.execute("""
        INSERT INTO user_accounts (user_id, account_id)
        VALUES (?, ?)
    """, (user_id, new_account_id))

    conn.commit()
    conn.close()

    session["message"] = "Account created successfully!"

    return redirect(url_for("home"))
#signup
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or len(password) < 8:
            return "Username required and password must be at least 8 characters."

        conn = get_db_connection()

        existing_user = conn.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if existing_user:
            conn.close()
            return "Username already exists!"

        hashed_password = generate_password_hash(password)

        cursor = conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )

        user_id = cursor.lastrowid

        cursor = conn.execute("""
            INSERT INTO accounts
            (holder_name, account_type, balance)
            VALUES (?, ?, ?)
        """, (username, "Savings Account", 0))

        account_id = cursor.lastrowid

        conn.execute("""
            INSERT INTO user_accounts (user_id, account_id)
            VALUES (?, ?)
        """, (user_id, account_id))

        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("signup.html")
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect(url_for("home"))

        return "Invalid username or password!"

    return render_template("login.html")
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
