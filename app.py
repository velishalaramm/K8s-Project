from flask import Flask, render_template, request, redirect
import sqlite3
import pandas as pd

app = Flask(__name__)

DB_NAME = "expenses.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT,
        amount INTEGER,
        description TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

MONTHLY_INCOME = 80000

@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":
        category = request.form["category"]
        amount = int(request.form["amount"])
        description = request.form["description"]

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO expenses(category, amount, description)
        VALUES (?, ?, ?)
        """, (category, amount, description))

        conn.commit()
        conn.close()

        return redirect("/")

    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query("SELECT * FROM expenses", conn)

    conn.close()

    total_expense = df["amount"].sum() if not df.empty else 0
    savings = MONTHLY_INCOME - total_expense

    category_data = {}

    if not df.empty:
        category_data = df.groupby("category")["amount"].sum().to_dict()

    recent_transactions = []

    if not df.empty:
        recent_transactions = df.tail(5).values.tolist()

    return render_template(
        "index.html",
        income=MONTHLY_INCOME,
        total_expense=total_expense,
        savings=savings,
        category_data=category_data,
        recent_transactions=recent_transactions
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)