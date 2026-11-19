"""Minimal library management web app."""
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask, request, session, redirect,
    render_template, flash, url_for,
)
from werkzeug.security import generate_password_hash, check_password_hash

from db import init_db, get_db, next_unique_id

app = Flask(__name__)
app.secret_key = "change-this-secret-in-production"
LOAN_DAYS = 14

init_db()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def current_user():
    if "uid" not in session:
        return None
    return get_db().execute(
        "SELECT * FROM users WHERE id = ?", (session["uid"],)
    ).fetchone()


@app.context_processor
def inject_user():
    return {"user": current_user()}


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "uid" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def loan_stats(loan):
    """Return (days_borrowed, days_remaining, overdue)."""
    now = datetime.utcnow()
    borrowed = datetime.fromisoformat(loan["borrowed_at"])
    due = datetime.fromisoformat(loan["due_at"])
    days_borrowed = (now - borrowed).days
    days_remaining = (due - now).days
    return days_borrowed, days_remaining, now > due


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        role = request.form["role"]
        unique_id = next_unique_id(role)
        try:
            with get_db() as conn:
                conn.execute(
                    "INSERT INTO users (unique_id, name, email, password, role) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        unique_id,
                        request.form["name"].strip(),
                        request.form["email"].strip().lower(),
                        generate_password_hash(request.form["password"]),
                        role,
                    ),
                )
            flash(f"Account created. Your ID is {unique_id}. Please log in.")
            return redirect(url_for("login"))
        except Exception as e:
            flash(f"Error: {e}")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        if user and check_password_hash(user["password"], password):
            session["uid"] = user["id"]
            return redirect(url_for("books"))
        flash("Invalid email or password.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Books
# ---------------------------------------------------------------------------
@app.route("/")
@app.route("/categories")
@login_required
def categories():
    """Shows the category folders"""
    conn = get_db()
    rows = conn.execute("""
        SELECT category, COUNT(*) as book_count 
        FROM books 
        GROUP BY category
    """).fetchall()
    return render_template("categories.html", categories=rows)

@app.route("/books")
@login_required
def books():
    """Shows books, filtered by category folder"""
    category = request.args.get("category", "").strip()
    q = request.args.get("q", "").strip()
    conn = get_db()
    
    query = "SELECT * FROM books WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)
        
    if q:
        query += " AND (title LIKE ? OR author LIKE ? OR code LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])

    query += " ORDER BY title"
    rows = conn.execute(query, params).fetchall()
    
    return render_template("books.html", books=rows, q=q, current_category=category)

@app.route("/books/add", methods=["POST"])
@login_required
def add_book():
    if current_user()["role"] != "librarian":
        return "Forbidden", 403
    title = request.form["title"].strip()
    author = request.form.get("author", "").strip()
    category = request.form.get("category", "General").strip()
    
    if not title:
        flash("Title is required.")
        return redirect(url_for("books"))

    code = "BK-" + str(int(datetime.utcnow().timestamp()))[-6:]
    with get_db() as conn:
        conn.execute(
            "INSERT INTO books (code, title, author, category) VALUES (?, ?, ?, ?)",
            (code, title, author, category),
        )
    flash(f"Book added ({code}) to {category}.")
    return redirect(url_for("books", category=category))


# ---------------------------------------------------------------------------
# Borrow / Return
# ---------------------------------------------------------------------------
@app.route("/borrow/<int:book_id>", methods=["POST"])
@login_required
def borrow(book_id):
    conn = get_db()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    if not book or book["available"] < 1:
        flash("Book is not available.")
        return redirect(url_for("books"))

    due_at = (datetime.utcnow() + timedelta(days=LOAN_DAYS)).isoformat()
    borrowed_at = datetime.utcnow().isoformat()

    with conn:
        conn.execute(
            "UPDATE books SET available = available - 1 WHERE id = ?",
            (book_id,),
        )
        conn.execute(
            "INSERT INTO loans (book_id, user_id, borrowed_at, due_at) "
            "VALUES (?, ?, ?, ?)",
            (book_id, session["uid"], borrowed_at, due_at),
        )
    flash(f"Borrowed! Please return within {LOAN_DAYS} days.")
    return redirect(url_for("loans"))


@app.route("/return/<int:loan_id>", methods=["POST"])
@login_required
def return_book(loan_id):
    conn = get_db()
    loan = conn.execute(
        "SELECT * FROM loans WHERE id = ?", (loan_id,)
    ).fetchone()
    me = current_user()

    if not loan or loan["returned_at"]:
        flash("Loan not found or already returned.")
        return redirect(url_for("loans"))
    
    # Only the student who borrowed it, or a librarian, can return it
    if loan["user_id"] != me["id"] and me["role"] != "librarian":
        return "Forbidden", 403

    with conn:
        conn.execute(
            "UPDATE loans SET returned_at = ? WHERE id = ?",
            (datetime.utcnow().isoformat(), loan_id),
        )
        conn.execute(
            "UPDATE books SET available = available + 1 WHERE id = ?",
            (loan["book_id"],),
        )
    flash("Book returned. Thank you!")
    return redirect(url_for("loans"))


# ---------------------------------------------------------------------------
# Loans view
# ---------------------------------------------------------------------------
@app.route("/loans")
@login_required
def loans():
    me = current_user()
    conn = get_db()

    if me["role"] == "librarian":
        # Librarian sees ALL active loans from ALL students
        rows = conn.execute("""
            SELECT l.*, b.title,
                   u.unique_id AS student_id, u.name AS student_name
            FROM loans l
            JOIN books b ON b.id = l.book_id
            JOIN users u ON u.id = l.user_id
            WHERE l.returned_at IS NULL
            ORDER BY l.due_at
        """).fetchall()
    else:
        # Student sees ONLY their OWN active loans (returned books disappear)
        rows = conn.execute("""
            SELECT l.*, b.title
            FROM loans l
            JOIN books b ON b.id = l.book_id
            WHERE l.user_id = ? AND l.returned_at IS NULL
            ORDER BY l.due_at
        """, (me["id"],)).fetchall()

    enriched = [(row, *loan_stats(row)) for row in rows]
    return render_template("loans.html", loans=enriched)


if __name__ == "__main__":
    app.run(debug=True)