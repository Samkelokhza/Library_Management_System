"""Database setup and helpers for the library app."""
import sqlite3

DB_FILE = "library.db"

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            unique_id TEXT UNIQUE NOT NULL,
            name      TEXT NOT NULL,
            email     TEXT UNIQUE NOT NULL,
            password  TEXT NOT NULL,
            role      TEXT CHECK(role IN ('student','librarian')) NOT NULL
        );

        CREATE TABLE IF NOT EXISTS books (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            code      TEXT UNIQUE NOT NULL,
            title     TEXT NOT NULL,
            author    TEXT,
            category  TEXT NOT NULL DEFAULT 'General',  -- NEW COLUMN
            available INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS loans (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id     INTEGER NOT NULL,
            user_id     INTEGER NOT NULL,
            borrowed_at TEXT NOT NULL,
            due_at      TEXT NOT NULL,
            returned_at TEXT,
            FOREIGN KEY(book_id) REFERENCES books(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """)

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def next_unique_id(role):
    prefix = "STU" if role == "student" else "LIB"
    with get_db() as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM users WHERE role = ?", (role,)
        ).fetchone()[0]
    return f"{prefix}-2024-{count + 1:04d}"