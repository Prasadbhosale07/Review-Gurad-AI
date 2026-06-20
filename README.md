# 🔍 ReviewGuard AI — Fake Review Detection System
**MCA Final Year Project | Full-Stack + Machine Learning**

---

## 🗂 Project Structure

```
fake_review_system/
├── frontend/
│   ├── index.html          ← Single-page application (auth + app)
│   ├── css/
│   │   └── style.css       ← Dark forensic theme, responsive layout
│   └── js/
│       └── app.js          ← Auth, analyzer, dashboard, history logic
│
├── backend/
│   ├── app.py              ← Flask REST API (predict, auth, dashboard, history)
│   └── requirements.txt    ← Python dependencies
│
├── model/
│   ├── train_model.py      ← ML training script (TF-IDF + Logistic Regression)
│   ├── model.pkl           ← Saved model (generated after training)
│   └── vectorizer.pkl      ← Saved TF-IDF vectorizer (generated after training)
│
├── database/
│   └── schema.sql          ← MySQL database schema
│
└── README.md
```

---

## ⚙️ Tech Stack

| Layer       | Technology                              |
|-------------|------------------------------------------|
| Frontend    | HTML5, CSS3 (custom), Vanilla JS, Chart.js |
| Backend     | Python 3.10+, Flask, Flask-CORS          |
| ML Model    | scikit-learn (TF-IDF + Logistic Regression) |
| Database    | MySQL 8.x                               |
| Auth        | Session-based (Werkzeug password hashing) |

---

## 🚀 Step-by-Step Setup

### Prerequisites
- Python 3.10 or 3.11 (recommended — avoid 3.14)
- MySQL 8.x installed and running
- A browser (Chrome / Firefox)

---

### STEP 1 — Set Up MySQL Database

1. Open MySQL Workbench or your MySQL client.
2. Run the schema file:

```sql
SOURCE /path/to/fake_review_system/database/schema.sql;
```

Or paste the content of `database/schema.sql` directly and execute it.

This creates:
- Database: `fake_review_system`
- Tables: `users`, `reviews`

---

### STEP 2 — Configure Database Password

Open `backend/app.py` and find this section near the top:

```python
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',
    'password': '',      # ← PUT YOUR MySQL PASSWORD HERE
    'database': 'fake_review_system',
}
```

Update `'password'` to your MySQL root password.

---

### STEP 3 — Install Python Dependencies

Open a terminal in the `backend/` folder:

```bash
cd fake_review_system/backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

---

### STEP 4 — Train the Machine Learning Model

```bash
cd ../model

python train_model.py
```

You should see output like:
```
✅ Model Accuracy: 95.00%
✅ model.pkl saved
✅ vectorizer.pkl saved
🎉 Training complete!
```

This generates `model.pkl` and `vectorizer.pkl` in the `model/` folder.

---

### STEP 5 — Start the Flask Backend

```bash
cd ../backend
python app.py
```

You should see:
```
✅ ML model loaded successfully.
* Running on http://127.0.0.1:5000
```

Keep this terminal open.

---

### STEP 6 — Open the Frontend

Simply open `frontend/index.html` in your browser:

**Option A (direct):**
- Double-click `frontend/index.html`

**Option B (VS Code Live Server):**
- Right-click `index.html` → "Open with Live Server"

**Option C (Python simple server):**
```bash
cd fake_review_system/frontend
python -m http.server 8080
# Open: http://localhost:8080
```

---

### STEP 7 — Register & Use the System

1. On the login page, click **Register**
2. Create an account (username + password)
3. Log in
4. Paste any review in the **Analyzer** tab
5. Click **Analyze Review**
6. View results: verdict, confidence score, and detected signals
7. Check **Dashboard** for stats and charts
8. View full history in the **History** tab

---

## 📡 API Endpoints

| Method | Endpoint          | Description                        | Auth Required |
|--------|-------------------|------------------------------------|---------------|
| POST   | `/api/register`   | Create new user account            | No            |
| POST   | `/api/login`      | Login and start session            | No            |
| POST   | `/api/logout`     | End session                        | No            |
| GET    | `/api/auth/status`| Check if user is logged in         | No            |
| POST   | `/api/predict`    | Analyze review text                | ✅ Yes         |
| GET    | `/api/dashboard`  | Stats, charts, recent reviews      | ✅ Yes         |
| GET    | `/api/history`    | Paginated review history           | ✅ Yes         |
| GET    | `/api/health`     | Server health check                | No            |

### POST `/api/predict` — Request Body
```json
{
  "review_text": "This product is absolutely amazing! Best purchase ever!!!"
}
```

### POST `/api/predict` — Response
```json
{
  "prediction": "Fake",
  "confidence": 92.4,
  "is_fake": true,
  "signals": [
    "Excessive use of exclamation marks",
    "Overuse of superlative language",
    "Promotional call-to-action language"
  ]
}
```

---

## 🧠 ML Model Details

| Property        | Value                            |
|-----------------|----------------------------------|
| Algorithm       | Logistic Regression              |
| Features        | TF-IDF (unigrams + bigrams, max 5000 features) |
| Preprocessing   | Lowercase → Remove punctuation → Remove stopwords |
| Classes         | `0` = Genuine, `1` = Fake        |
| Class weighting | `balanced` (handles imbalance)   |

**Fake signals detected by rule-based layer:**
- Excessive `!` marks (3+)
- Multiple ALL-CAPS words
- Superlative language overuse (best, amazing, perfect…)
- Repetitive praise keywords
- Promotional CTAs (buy now, must buy…)
- Incentivized/sponsored language
- Very short reviews with generic star claims

---

## 🎨 UI Features

- **Dark forensic theme** — professional investigator aesthetic
- **Responsive layout** — works on desktop and tablet
- **Single-page app** — auth + full app, no page reloads
- **Loading states** — spinner on analyze button
- **Toast notifications** — success/error feedback
- **Confidence bar** — animated fill (red = fake, green = genuine)
- **Signal chips** — yellow warning tags for detected patterns
- **Doughnut chart** — fake vs genuine ratio
- **Bar chart** — 7-day activity trend
- **Paginated history** — 10 reviews per page

---

## 🔧 Troubleshooting

**"ML model not loaded"**
→ Run `python model/train_model.py` first.

**MySQL connection error**
→ Check DB_CONFIG password in `backend/app.py`. Ensure MySQL service is running.

**CORS error in browser**
→ Make sure Flask is running on port 5000 and `flask-cors` is installed.

**pip install fails**
→ Use Python 3.10 or 3.11. Python 3.14 has no pre-built wheels for ML packages.

**"Authentication required" on API**
→ You must log in first. Sessions use cookies — open the HTML file from a server (not `file://`).

---

## 👤 Author

- **Project:** Fake Review Detection System
- **Purpose:** MCA Final Year Project
- **Stack:** Flask + MySQL + scikit-learn + Vanilla JS

---

*Built with precision for academic demonstration and real-world applicability.*
