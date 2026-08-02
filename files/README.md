# Simple URL Shortener (Flask + SQLite)

A minimal full-stack URL shortener:
- **Backend:** Flask (Python)
- **Database:** SQLite (file-based, no setup needed)
- **Frontend:** Plain HTML/CSS/JS served by Flask

---

## 📁 Project Structure

```
url_shortener/
│
├── app.py                 # Flask backend (API + redirect logic)
├── requirements.txt        # Python dependencies
├── urls.db                 # SQLite database (auto-created on first run)
│
├── templates/
│   └── index.html          # Frontend page
│
└── static/
    ├── style.css            # Styling
    └── script.js            # Frontend logic (calls the API)
```

---

## 🛠 Step-by-Step Setup in VS Code

### Step 1 — Open the project folder
1. Open **VS Code**.
2. `File → Open Folder...` → select the `url_shortener` folder.
3. Make sure the **Python extension** (by Microsoft) is installed in VS Code.

### Step 2 — Create a virtual environment (recommended)
Open the VS Code terminal (`` Ctrl+` `` or `Terminal → New Terminal`) and run:

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` appear at the start of your terminal line — that means it's active.

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Select the Python interpreter in VS Code
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac) → type **"Python: Select Interpreter"**.
2. Choose the interpreter inside your `venv` folder (it'll be listed, usually marked "Recommended").

### Step 5 — Run the server
In the terminal:
```bash
python app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

The first time you run it, `app.py` automatically creates `urls.db` with the required table — no manual database setup needed.

### Step 6 — Use the app
Open your browser and go to:
```
http://127.0.0.1:5000
```

- Paste a long URL (must start with `http://` or `https://`) and click **Shorten**.
- You'll get back a short link like `http://127.0.0.1:5000/aB3xY9`.
- Visiting that short link redirects you to the original URL.
- The table on the page shows recently shortened links and their click counts.

---

## 🔌 API Reference

### `POST /api/shorten`
Create a short URL.

**Request body:**
```json
{ "url": "https://example.com/some/very/long/path" }
```

**Response (201):**
```json
{
  "short_code": "aB3xY9",
  "short_url": "http://127.0.0.1:5000/aB3xY9",
  "original_url": "https://example.com/some/very/long/path"
}
```

### `GET /api/urls`
Returns a JSON list of all shortened URLs (short code, original URL, created date, click count).

### `GET /<short_code>`
Redirects (HTTP 302) to the original long URL, and increments its click counter.
Returns a JSON 404 error if the short code doesn't exist.

---

## 🧪 Testing with curl (optional)

```bash
curl -X POST http://127.0.0.1:5000/api/shorten \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"https://www.anthropic.com\"}"
```

Then visit the returned `short_url` in your browser to confirm the redirect works.

---

## 💡 Notes / Possible Extensions

- Short codes are 6-character random alphanumeric strings (~56 billion combinations), regenerated on collision.
- If you shorten the same URL twice, it returns the **same** existing short code rather than creating a duplicate.
- To reset everything, just stop the server and delete `urls.db` — a fresh one will be created next run.
- Ideas to extend this: custom short codes, expiring links, user accounts, QR code generation, analytics dashboard.
