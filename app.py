
from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = "library123"

DATABASE = "library.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database tables
def create_tables():
    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        category TEXT,
        quantity INTEGER NOT NULL
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS issues (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER,
        member_id INTEGER,
        issue_date TEXT,
        due_date TEXT,
        return_date TEXT
    )
    """)

    conn.commit()
    conn.close()


# Login page
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["admin"] = username
            return redirect("/dashboard")

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect("/")

    conn = get_db()

    total_books = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    total_members = conn.execute(
        "SELECT COUNT(*) FROM members"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_books=total_books,
        total_members=total_members
    )


# Book management
@app.route("/books", methods=["GET", "POST"])
def books():

    if "admin" not in session:
        return redirect("/")

    conn = get_db()

    if request.method == "POST":

        title = request.form["title"]
        author = request.form["author"]
        category = request.form["category"]
        quantity = request.form["quantity"]

        conn.execute("""
        INSERT INTO books (title, author, category, quantity)
        VALUES (?, ?, ?, ?)
        """, (title, author, category, quantity))

        conn.commit()

    book_list = conn.execute(
        "SELECT * FROM books"
    ).fetchall()

    conn.close()

    return render_template(
        "books.html",
        book_list=book_list
    )


# Member management
@app.route("/members", methods=["GET", "POST"])
def members():

    if "admin" not in session:
        return redirect("/")

    conn = get_db()

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]

        conn.execute("""
        INSERT INTO members (name, phone)
        VALUES (?, ?)
        """, (name, phone))

        conn.commit()

    member_list = conn.execute(
        "SELECT * FROM members"
    ).fetchall()

    conn.close()

    return render_template(
        "members.html",
        member_list=member_list
    )


# Logout
@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")


# Run application
if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
