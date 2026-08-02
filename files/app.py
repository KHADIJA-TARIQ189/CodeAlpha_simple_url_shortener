"""
Simple URL Shortener
---------------------
Flask backend + SQLite database + basic frontend.

Run with:  python app.py
Then open: http://127.0.0.1:5000
"""

import sqlite3
import string
import random
from flask import Flask, request, jsonify, redirect, render_template, g, abort

app = Flask(__name__)

DATABASE = "urls.db"
SHORT_CODE_LENGTH = 6
CHARACTERS = string.ascii_letters + string.digits  # a-z, A-Z, 0-9


# -------------------------------------------------------------------
# Database helpers
# -------------------------------------------------------------------
def get_db():
    """Open a new database connection if one doesn't exist for this request."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """Close the database connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the urls table if it doesn't already exist."""
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                clicks INTEGER DEFAULT 0
            )
            """
        )
        db.commit()


# -------------------------------------------------------------------
# Short code generation
# -------------------------------------------------------------------
def generate_short_code(length=SHORT_CODE_LENGTH):
    """Generate a random alphanumeric short code."""
    return "".join(random.choice(CHARACTERS) for _ in range(length))


def get_unique_short_code():
    """Keep generating codes until we find one that isn't already used."""
    db = get_db()
    while True:
        code = generate_short_code()
        existing = db.execute(
            "SELECT id FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        if existing is None:
            return code


def is_valid_url(url):
    """Very basic URL validation."""
    return url.startswith("http://") or url.startswith("https://")


# -------------------------------------------------------------------
# Routes - Frontend
# -------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


# -------------------------------------------------------------------
# Routes - API
# -------------------------------------------------------------------
@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    """
    Accepts JSON: { "url": "https://example.com/some/long/path" }
    Returns JSON: { "short_code": "abc123", "short_url": "http://127.0.0.1:5000/abc123", "original_url": "..." }
    """
    data = request.get_json(silent=True)
    if not data or "url" not in data:
        return jsonify({"error": "Missing 'url' field in request body"}), 400

    original_url = data["url"].strip()

    if not original_url:
        return jsonify({"error": "URL cannot be empty"}), 400

    if not is_valid_url(original_url):
        return jsonify({"error": "URL must start with http:// or https://"}), 400

    db = get_db()

    # If this URL was already shortened before, return the existing short code
    existing = db.execute(
        "SELECT short_code FROM urls WHERE original_url = ?", (original_url,)
    ).fetchone()
    if existing:
        short_code = existing["short_code"]
    else:
        short_code = get_unique_short_code()
        db.execute(
            "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
            (short_code, original_url),
        )
        db.commit()

    short_url = request.host_url + short_code

    return jsonify(
        {
            "short_code": short_code,
            "short_url": short_url,
            "original_url": original_url,
        }
    ), 201


@app.route("/api/urls", methods=["GET"])
def list_urls():
    """Returns all shortened URLs (useful for debugging / a history view)."""
    db = get_db()
    rows = db.execute(
        "SELECT short_code, original_url, created_at, clicks FROM urls ORDER BY id DESC"
    ).fetchall()
    urls = [dict(row) for row in rows]
    return jsonify(urls)


# -------------------------------------------------------------------
# Routes - Redirect
# -------------------------------------------------------------------
@app.route("/<short_code>")
def redirect_to_original(short_code):
    """Looks up the short code and redirects to the original long URL."""
    db = get_db()
    row = db.execute(
        "SELECT original_url FROM urls WHERE short_code = ?", (short_code,)
    ).fetchone()

    if row is None:
        abort(404, description="Short URL not found")

    # increment click counter
    db.execute(
        "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (short_code,)
    )
    db.commit()

    return redirect(row["original_url"])


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": str(e.description)}), 404


# -------------------------------------------------------------------
# Entry point
# -------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
