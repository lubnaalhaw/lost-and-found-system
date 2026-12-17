"""SQLite database for the Lost & Found system.

DB_PATH comes from the environment so Docker can keep the file inside a
volume (the data then survives container restarts and re-creation).
"""
import hashlib
import hmac
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "data", "lostfound.db"))

SAMPLE_ITEMS = [
    ("Black Wallet", "Accessories", "2026-11-01", "Lost", "Black leather wallet", "Library"),
    ("Samsung Phone", "Electronics", "2026-11-02", "Found", "Samsung mobile phone", "University Hall"),
    ("Blue Jacket", "Clothing", "2026-11-03", "Lost", "Blue winter jacket", "Cafeteria"),
    ("Math Book", "Books", "2026-11-04", "Found", "Mathematics textbook", "Classroom"),
]

# demo accounts (password for all: 123456)
SAMPLE_USERS = [
    ("Ahmed Ali", "ahmed@example.com", "Student"),
    ("Lubna Alhaw", "lubna@example.com", "Admin"),
    ("Sara Hassan", "sara@example.com", "Student"),
]


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return salt.hex() + "$" + digest.hex()


def verify_password(password, stored):
    try:
        salt_hex, _ = stored.split("$", 1)
        expected = hash_password(password, bytes.fromhex(salt_hex))
    except ValueError:
        return False
    return hmac.compare_digest(expected, stored)


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    return db


def init_db(seed=True):
    db = get_connection()
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            email         TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role          TEXT NOT NULL CHECK(role IN ('Student', 'Admin')),
            status        TEXT NOT NULL DEFAULT 'Active',
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name   TEXT NOT NULL,
            category    TEXT NOT NULL,
            item_date   TEXT NOT NULL,
            status      TEXT NOT NULL CHECK(status IN ('Lost', 'Found')),
            description TEXT,
            location    TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    if seed:
        if db.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0:
            db.executemany("""
                INSERT INTO items (item_name, category, item_date, status, description, location)
                VALUES (?, ?, ?, ?, ?, ?)
            """, SAMPLE_ITEMS)
        if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
                [(n, e, hash_password("123456"), r) for n, e, r in SAMPLE_USERS],
            )
    db.commit()
    db.close()


if __name__ == "__main__":
    init_db()
    print("Database ready at", DB_PATH)
