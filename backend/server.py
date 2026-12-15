"""Lost & Found backend: a small JSON API (Python standard library only)."""
import json
import os
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from db import DB_PATH, get_connection, hash_password, init_db, verify_password

HOST = os.environ.get("HOST", "0.0.0.0")   # 0.0.0.0 so Docker can expose it
PORT = int(os.environ.get("PORT", "8000"))
MAX_BODY = 100_000
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CATEGORIES = {"Electronics", "Clothing", "Accessories", "Books", "Other"}


class Handler(BaseHTTPRequestHandler):

    # ---------- helpers ----------
    def send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length <= 0 or length > MAX_BODY:
                return None
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            return data if isinstance(data, dict) else None
        except (ValueError, UnicodeDecodeError):
            return None

    @staticmethod
    def text(data, key):
        value = data.get(key, "")
        return value.strip() if isinstance(value, str) else ""

    # ---------- routes ----------
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            return self.send_json({"status": "ok"})
        if path == "/api/items":
            db = get_connection()
            rows = db.execute("""
                SELECT id, item_name, category, item_date, status, description, location
                FROM items ORDER BY id DESC
            """).fetchall()
            db.close()
            return self.send_json([dict(r) for r in rows])
        if path == "/api/users":
            db = get_connection()
            rows = db.execute(
                "SELECT id, name, email, role, status FROM users ORDER BY id"
            ).fetchall()
            db.close()
            return self.send_json([dict(r) for r in rows])
        self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        path = urlparse(self.path).path
        data = self.read_json()
        if data is None:
            return self.send_json({"error": "Invalid or missing JSON body"}, 400)

        if path == "/api/items":
            return self.add_item(data)
        if path == "/api/register":
            return self.register(data)
        if path == "/api/login":
            return self.login(data)
        self.send_json({"error": "Not found"}, 404)

    # ---------- actions ----------
    def add_item(self, data):
        item = {k: self.text(data, k) for k in
                ("item_name", "category", "item_date", "status", "description", "location")}
        if not all(item.values()):
            return self.send_json({"error": "Please fill in all fields."}, 400)
        if item["status"] not in ("Lost", "Found"):
            return self.send_json({"error": "Status must be Lost or Found."}, 400)
        if item["category"] not in CATEGORIES:
            return self.send_json({"error": "Invalid category."}, 400)
        db = get_connection()
        cur = db.execute("""
            INSERT INTO items (item_name, category, item_date, status, description, location)
            VALUES (:item_name, :category, :item_date, :status, :description, :location)
        """, item)
        db.commit()
        db.close()
        self.send_json({"id": cur.lastrowid, **item}, 201)

    def register(self, data):
        name, email = self.text(data, "name"), self.text(data, "email").lower()
        password, role = self.text(data, "password"), self.text(data, "role") or "Student"
        if not name or not email or not password:
            return self.send_json({"error": "Please fill in all fields."}, 400)
        if not EMAIL_RE.match(email):
            return self.send_json({"error": "Please enter a valid email address."}, 400)
        if len(password) < 6:
            return self.send_json({"error": "Password must contain at least 6 characters."}, 400)
        if role not in ("Student", "Admin"):
            return self.send_json({"error": "Invalid role."}, 400)
        db = get_connection()
        try:
            cur = db.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (name, email, hash_password(password), role),
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.close()
            return self.send_json({"error": "This email is already registered."}, 409)
        db.close()
        self.send_json({"id": cur.lastrowid, "name": name, "email": email, "role": role}, 201)

    def login(self, data):
        email, password = self.text(data, "email").lower(), self.text(data, "password")
        db = get_connection()
        row = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()
        if row is None or not verify_password(password, row["password_hash"]):
            return self.send_json({"error": "Wrong email or password."}, 401)
        self.send_json({"id": row["id"], "name": row["name"],
                        "email": row["email"], "role": row["role"]})


if __name__ == "__main__":
    init_db()  # tables + sample data when the database is new
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"API running on port {PORT} (database: {DB_PATH})", flush=True)
    server.serve_forever()
