from flask import Flask, render_template, request, redirect, url_for, flash, session
import random
import datetime

USE_DEMO = False
DEMO_USERS = {}
DEMO_TRANSACTIONS = {}

try:
    from database import mydb, cursor, createcustomertable
    createcustomertable()
except Exception:
    USE_DEMO = True
    mydb = None
    cursor = None

app = Flask(__name__)
app.secret_key = "replace-with-a-secure-key"


def ensure_safe_username(username):
    if not username.isalnum():
        raise ValueError("Invalid username")
    return username


def get_user(username):
    if USE_DEMO:
        return DEMO_USERS.get(username)

    cursor.execute(
        "SELECT username, password, name, age, city, balance, account_number FROM customers WHERE username = %s",
        (username,)
    )
    return cursor.fetchone()


def get_user_by_account(account_number):
    if USE_DEMO:
        for user in DEMO_USERS.values():
            if user[6] == account_number:
                return (user[0], user[5])
        return None

    cursor.execute(
        "SELECT username, balance FROM customers WHERE account_number = %s",
        (account_number,)
    )
    return cursor.fetchone()


def create_user(username, password, name, age, city):
    if get_user(username):
        return None

    account_number = random.randint(10000000, 99999999)
    while get_user_by_account(account_number):
        account_number = random.randint(10000000, 99999999)

    if USE_DEMO:
        DEMO_USERS[username] = (
            username,
            password,
            name,
            age,
            city,
            0,
            account_number,
        )
        DEMO_TRANSACTIONS[username] = []
    else:
        cursor.execute(
            "INSERT INTO customers (username, password, name, age, city, balance, account_number, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (username, password, name, age, city, 0, account_number, 1)
        )
        mydb.commit()
        create_transaction_table(username)

    return account_number


def create_transaction_table(username):
    if USE_DEMO:
        return

    username = ensure_safe_username(username)
    cursor.execute(
        f"CREATE TABLE IF NOT EXISTS {username}_transaction (timedate VARCHAR(30), account_number INTEGER, remarks VARCHAR(100), amount INTEGER)"
    )
    mydb.commit()


def get_balance(username):
    user = get_user(username)
    return user[5] if user else None


def get_account_number(username):
    user = get_user(username)
    return user[6] if user else None


def add_transaction(username, account_number, remarks, amount):
    if USE_DEMO:
        DEMO_TRANSACTIONS.setdefault(username, []).append(
            (
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                account_number,
                remarks,
                amount,
            )
        )
        return

    username = ensure_safe_username(username)
    create_transaction_table(username)
    cursor.execute(
        f"INSERT INTO {username}_transaction (timedate, account_number, remarks, amount) VALUES (%s, %s, %s, %s)",
        (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), account_number, remarks, amount)
    )
    mydb.commit()


def get_transactions(username):
    if USE_DEMO:
        return sorted(DEMO_TRANSACTIONS.get(username, []), reverse=True)

    username = ensure_safe_username(username)
    create_transaction_table(username)
    cursor.execute(
        f"SELECT timedate, account_number, remarks, amount FROM {username}_transaction ORDER BY timedate DESC"
    )
    return cursor.fetchall()


def update_balance(username, new_balance):
    if USE_DEMO:
        current = DEMO_USERS.get(username)
        if current:
            DEMO_USERS[username] = (
                current[0],
                current[1],
                current[2],
                current[3],
                current[4],
                new_balance,
                current[6],
            )
        return

    cursor.execute(
        "UPDATE customers SET balance = %s WHERE username = %s",
        (new_balance, username)
    )
    mydb.commit()


def deposit(username, amount):
    balance = get_balance(username)
    if balance is None:
        return False, "User not found"

    new_balance = balance + amount
    update_balance(username, new_balance)
    account_number = get_account_number(username)
    add_transaction(username, account_number, "Amount Deposit", amount)
    return True, new_balance


def withdraw(username, amount):
    balance = get_balance(username)
    if balance is None:
        return False, "User not found"
    if amount > balance:
        return False, "Insufficient balance"

    new_balance = balance - amount
    update_balance(username, new_balance)
    account_number = get_account_number(username)
    add_transaction(username, account_number, "Amount Withdraw", amount)
    return True, new_balance


def transfer(sender, receiver_account, amount):
    sender_balance = get_balance(sender)
    if sender_balance is None:
        return False, "Sender not found"
    if amount > sender_balance:
        return False, "Insufficient balance"

    receiver = get_user_by_account(receiver_account)
    if not receiver:
        return False, "Receiver account number does not exist"

    receiver_username, receiver_balance = receiver
    sender_account_number = get_account_number(sender)

    update_balance(sender, sender_balance - amount)
    update_balance(receiver_username, receiver_balance + amount)

    add_transaction(sender, sender_account_number, f"Fund Transfer -> {receiver_account}", amount)
    add_transaction(receiver_username, sender_account_number, f"Fund Transfer From {sender_account_number}", amount)

    return True, get_balance(sender)


@app.route("/")
def index():
    if session.get("username"):
        return redirect(url_for("dashboard"))
    return render_template("index.html", use_demo=USE_DEMO)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        city = request.form.get("city", "").strip()

        if not username or not password or not name or not age or not city:
            flash("All fields are required.")
            return redirect(url_for("signup"))

        try:
            account_number = create_user(username, password, name, int(age), city)
        except ValueError:
            flash("Username may only contain letters and numbers.")
            return redirect(url_for("signup"))

        if not account_number:
            flash("Username already exists. Please choose another.")
            return redirect(url_for("signup"))

        flash(f"Account created successfully. Your account number is {account_number}.")
        return redirect(url_for("index"))

    return render_template("signup.html")


@app.route("/signin", methods=["POST"])
def signin():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    if not username or not password:
        flash("Username and password are required.")
        return redirect(url_for("index"))

    user = get_user(username)
    if not user or user[1] != password:
        flash("Invalid username or password.")
        return redirect(url_for("index"))

    session["username"] = username
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    username = session.get("username")
    if not username:
        return redirect(url_for("index"))

    user = get_user(username)
    if not user:
        session.pop("username", None)
        flash("User session is invalid.")
        return redirect(url_for("index"))

    balance = user[5]
    account_number = user[6]
    transactions = get_transactions(username)
    return render_template(
        "dashboard.html",
        username=username,
        balance=balance,
        account_number=account_number,
        transactions=transactions,
        use_demo=USE_DEMO,
    )


@app.route("/deposit", methods=["POST"])
def deposit_route():
    username = session.get("username")
    if not username:
        return redirect(url_for("index"))

    try:
        amount = int(request.form.get("amount", 0))
    except ValueError:
        flash("Enter a valid amount.")
        return redirect(url_for("dashboard"))

    success, result = deposit(username, amount)
    flash(result if not success else f"Deposit successful. New balance: {result}")
    return redirect(url_for("dashboard"))


@app.route("/withdraw", methods=["POST"])
def withdraw_route():
    username = session.get("username")
    if not username:
        return redirect(url_for("index"))

    try:
        amount = int(request.form.get("amount", 0))
    except ValueError:
        flash("Enter a valid amount.")
        return redirect(url_for("dashboard"))

    success, result = withdraw(username, amount)
    flash(result if not success else f"Withdrawal successful. New balance: {result}")
    return redirect(url_for("dashboard"))


@app.route("/transfer", methods=["POST"])
def transfer_route():
    username = session.get("username")
    if not username:
        return redirect(url_for("index"))

    try:
        receiver = int(request.form.get("receiver", 0))
        amount = int(request.form.get("amount", 0))
    except ValueError:
        flash("Enter valid values for receiver account and amount.")
        return redirect(url_for("dashboard"))

    success, result = transfer(username, receiver, amount)
    flash(result if not success else f"Transfer successful. New balance: {result}")
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
