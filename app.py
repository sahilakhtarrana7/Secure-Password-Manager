from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from cryptography.fernet import Fernet
import bcrypt
import sqlite3
import os
import base64
import hashlib

app = Flask(__name__)
app.secret_key = os.urandom(24)

DB_PATH = "passwords.db"

# ── Database Setup ─────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    master_hash TEXT NOT NULL
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS passwords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    site_name TEXT NOT NULL,
                    username TEXT NOT NULL,
                    encrypted_password TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )''')
    conn.commit()
    conn.close()

# ── Encryption Helpers ─────────────────────────────────────────
def derive_key(master_password: str) -> bytes:
    """Derive a Fernet key from the master password using SHA-256."""
    digest = hashlib.sha256(master_password.encode()).digest()
    return base64.urlsafe_b64encode(digest)

def encrypt_password(plain: str, master_password: str) -> str:
    key = derive_key(master_password)
    f = Fernet(key)
    return f.encrypt(plain.encode()).decode()

def decrypt_password(token: str, master_password: str) -> str:
    key = derive_key(master_password)
    f = Fernet(key)
    return f.decrypt(token.encode()).decode()

# ── Routes ─────────────────────────────────────────────────────
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("vault"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        master   = request.form["master_password"]
        if not username or not master:
            return render_template("register.html", error="All fields are required.")
        hashed = bcrypt.hashpw(master.encode(), bcrypt.gensalt()).decode()
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("INSERT INTO users (username, master_hash) VALUES (?,?)", (username, hashed))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            return render_template("register.html", error="Username already exists.")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        master   = request.form["master_password"]
        conn = sqlite3.connect(DB_PATH)
        row = conn.execute("SELECT id, master_hash FROM users WHERE username=?", (username,)).fetchone()
        conn.close()
        if row and bcrypt.checkpw(master.encode(), row[1].encode()):
            session["user_id"]  = row[0]
            session["username"] = username
            session["master"]   = master   # kept in session only (never stored in DB)
            return redirect(url_for("vault"))
        return render_template("login.html", error="Invalid username or master password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/vault")
def vault():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("vault.html", username=session["username"])

# ── API Endpoints ───────────────────────────────────────────────
@app.route("/api/passwords", methods=["GET"])
def get_passwords():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    search = request.args.get("q", "").lower()
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, site_name, username, encrypted_password FROM passwords WHERE user_id=?",
        (session["user_id"],)
    ).fetchall()
    conn.close()
    result = []
    for row in rows:
        site = row[1]
        if search and search not in site.lower():
            continue
        try:
            plain = decrypt_password(row[3], session["master"])
        except Exception:
            plain = "⚠ Decryption error"
        result.append({"id": row[0], "site": site, "username": row[2], "password": plain})
    return jsonify(result)

@app.route("/api/passwords", methods=["POST"])
def add_password():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json()
    site     = data.get("site", "").strip()
    username = data.get("username", "").strip()
    plain    = data.get("password", "")
    if not site or not username or not plain:
        return jsonify({"error": "All fields required"}), 400
    encrypted = encrypt_password(plain, session["master"])
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO passwords (user_id, site_name, username, encrypted_password) VALUES (?,?,?,?)",
        (session["user_id"], site, username, encrypted)
    )
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/passwords/<int:pid>", methods=["DELETE"])
def delete_password(pid):
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM passwords WHERE id=? AND user_id=?", (pid, session["user_id"]))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
