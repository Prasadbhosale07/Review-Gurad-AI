"""
Fake Review Detection System - Flask Backend API
Author: MCA Final Year Project
Description: REST API for detecting fake reviews using ML model.
"""

import os
import re
import pickle
import string
import logging
from datetime import datetime
from functools import wraps

import nltk
import mysql.connector
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

# Download NLTK data
nltk.download('stopwords', quiet=True)
from nltk.corpus import stopwords

# ──────────────────────────────────────────────
# APP SETUP
# ──────────────────────────────────────────────

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'frd_secret_key_2024')
CORS(app, supports_credentials=True)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# LOAD ML MODEL
# ──────────────────────────────────────────────

MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', 'model')

def load_model():
    model_path = os.path.join(MODEL_DIR, 'model.pkl')
    vec_path   = os.path.join(MODEL_DIR, 'vectorizer.pkl')
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    with open(vec_path, 'rb') as f:
        vectorizer = pickle.load(f)
    return model, vectorizer

try:
    model, vectorizer = load_model()
    logger.info("✅ ML model loaded successfully.")
except Exception as e:
    logger.error(f"❌ Failed to load model: {e}")
    model, vectorizer = None, None


# ──────────────────────────────────────────────
# DATABASE CONNECTION
# ──────────────────────────────────────────────

DB_CONFIG = {
    'host':     os.environ.get('DB_HOST',     'localhost'),
    'user':     os.environ.get('DB_USER',     'root'),
    'password': os.environ.get('DB_PASSWORD', 'prasad8855'),        # ← update your MySQL password
    'database': os.environ.get('DB_NAME',     'fake_review_system'),
    'charset':  'utf8mb4',
}

def get_db():
    """Return a new MySQL connection."""
    return mysql.connector.connect(**DB_CONFIG)


# ──────────────────────────────────────────────
# TEXT PREPROCESSING
# ──────────────────────────────────────────────

stop_words = set(stopwords.words('english'))

def preprocess(text: str) -> str:
    """Lowercase → remove punctuation → strip stopwords."""
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\s+', ' ', text).strip()
    words = [w for w in text.split() if w not in stop_words]
    return ' '.join(words)


# ──────────────────────────────────────────────
# FAKE SIGNAL ANALYSIS  (reason hints)
# ──────────────────────────────────────────────

def analyze_signals(text: str) -> list:
    """Return a list of detected fake-review signals as human-readable strings."""
    signals = []
    lower = text.lower()
    words = lower.split()

    # Excessive exclamation marks
    if text.count('!') >= 3:
        signals.append("Excessive use of exclamation marks")

    # ALL CAPS words
    caps_words = [w for w in text.split() if w.isupper() and len(w) > 2]
    if len(caps_words) >= 2:
        signals.append("Multiple ALL-CAPS words detected")

    # Overly positive superlatives
    superlatives = ['best ever', 'greatest', 'perfect', 'amazing', 'incredible',
                    'unbelievable', 'life-changing', 'flawless', 'outstanding']
    hits = [s for s in superlatives if s in lower]
    if len(hits) >= 2:
        signals.append("Overuse of superlative language")

    # Generic repeated praise
    praise_words = ['amazing', 'love', 'perfect', 'great', 'excellent', 'wonderful']
    praise_count = sum(words.count(w) for w in praise_words)
    if praise_count >= 4:
        signals.append("Repetitive praise keywords")

    # Urgent call-to-action
    cta = ['buy now', 'buy it', 'must buy', 'buy this', 'purchase now', 'order now']
    if any(c in lower for c in cta):
        signals.append("Promotional call-to-action language")

    # Disclosure / incentivized
    incentive = ['received for free', 'free in exchange', 'given for review',
                 'sent to me', 'sponsored', 'discount in exchange']
    if any(i in lower for i in incentive):
        signals.append("Possible incentivized/sponsored review")

    # Very short with 5-star claim
    if len(words) < 15 and ('5 star' in lower or 'five star' in lower):
        signals.append("Very short review with generic rating claim")

    return signals


# ──────────────────────────────────────────────
# AUTH DECORATOR
# ──────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required.'}), 401
        return f(*args, **kwargs)
    return decorated


# ══════════════════════════════════════════════
# ROUTES
# ══════════════════════════════════════════════

# ── Auth: Register ──────────────────────────

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()

    if not username or not password:
        return jsonify({'error': 'Username and password are required.'}), 400
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters.'}), 400

    hashed = generate_password_hash(password)
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (username, hashed))
        db.commit()
        cur.close(); db.close()
        return jsonify({'message': 'Registration successful.'}), 201
    except mysql.connector.IntegrityError:
        return jsonify({'error': 'Username already exists.'}), 409
    except Exception as e:
        logger.error(e)
        return jsonify({'error': 'Registration failed.'}), 500


# ── Auth: Login ─────────────────────────────

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()

    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close(); db.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id']  = user['id']
            session['username'] = user['username']
            return jsonify({'message': 'Login successful.', 'username': user['username']})
        return jsonify({'error': 'Invalid credentials.'}), 401
    except Exception as e:
        logger.error(e)
        return jsonify({'error': 'Login failed.'}), 500


# ── Auth: Logout ────────────────────────────

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logged out.'})


# ── Auth: Status ────────────────────────────

@app.route('/api/auth/status', methods=['GET'])
def auth_status():
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'username': session['username']})
    return jsonify({'authenticated': False})


# ── PREDICT ─────────────────────────────────

@app.route('/api/predict', methods=['POST'])
@login_required
def predict():
    if model is None or vectorizer is None:
        return jsonify({'error': 'ML model not loaded. Run train_model.py first.'}), 503

    data = request.get_json()
    review_text = (data.get('review_text') or '').strip()

    if not review_text:
        return jsonify({'error': 'Review text cannot be empty.'}), 400
    if len(review_text) < 10:
        return jsonify({'error': 'Review is too short to analyze (min 10 characters).'}), 400

    # Preprocess + vectorize
    cleaned   = preprocess(review_text)
    vectorized = vectorizer.transform([cleaned])

    # Prediction
    pred_label = model.predict(vectorized)[0]
    proba      = model.predict_proba(vectorized)[0]
    confidence = float(max(proba)) * 100
    prediction = 'Fake' if pred_label == 1 else 'Genuine'

    # Signal analysis
    signals = analyze_signals(review_text)

    # Store in DB
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute(
            """INSERT INTO reviews (review_text, prediction, confidence, user_id)
               VALUES (%s, %s, %s, %s)""",
            (review_text, prediction, round(confidence, 2), session['user_id'])
        )
        db.commit()
        cur.close(); db.close()
    except Exception as e:
        logger.error(f"DB insert error: {e}")

    return jsonify({
        'prediction':  prediction,
        'confidence':  round(confidence, 2),
        'signals':     signals,
        'is_fake':     bool(pred_label == 1),
    })


# ── DASHBOARD STATS ─────────────────────────

@app.route('/api/dashboard', methods=['GET'])
@login_required
def dashboard():
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)

        # Overall stats for this user
        cur.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(prediction = 'Fake')    AS fake_count,
                SUM(prediction = 'Genuine') AS genuine_count,
                AVG(confidence)             AS avg_confidence
            FROM reviews WHERE user_id = %s
        """, (session['user_id'],))
        stats = cur.fetchone()

        # Last 10 reviews
        cur.execute("""
            SELECT id, LEFT(review_text,120) AS review_text,
                   prediction, confidence, created_at
            FROM reviews
            WHERE user_id = %s
            ORDER BY created_at DESC LIMIT 10
        """, (session['user_id'],))
        recent = cur.fetchall()

        # Daily trend (last 7 days)
        cur.execute("""
            SELECT DATE(created_at) AS day,
                   SUM(prediction='Fake')    AS fake,
                   SUM(prediction='Genuine') AS genuine
            FROM reviews
            WHERE user_id = %s AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            GROUP BY DATE(created_at)
            ORDER BY day ASC
        """, (session['user_id'],))
        trend = cur.fetchall()

        cur.close(); db.close()

        # Serialize dates
        for r in recent:
            r['created_at'] = r['created_at'].strftime('%Y-%m-%d %H:%M')
        for t in trend:
            t['day'] = t['day'].strftime('%Y-%m-%d')

        return jsonify({
            'stats':  stats,
            'recent': recent,
            'trend':  trend,
        })
    except Exception as e:
        logger.error(e)
        return jsonify({'error': 'Could not load dashboard.'}), 500


# ── HISTORY (paginated) ─────────────────────

@app.route('/api/history', methods=['GET'])
@login_required
def history():
    page     = max(1, int(request.args.get('page', 1)))
    per_page = 10
    offset   = (page - 1) * per_page

    try:
        db = get_db()
        cur = db.cursor(dictionary=True)

        cur.execute("SELECT COUNT(*) AS total FROM reviews WHERE user_id = %s",
                    (session['user_id'],))
        total = cur.fetchone()['total']

        cur.execute("""
            SELECT id, review_text, prediction, confidence, created_at
            FROM reviews WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
        """, (session['user_id'], per_page, offset))
        rows = cur.fetchall()
        cur.close(); db.close()

        for r in rows:
            r['created_at'] = r['created_at'].strftime('%Y-%m-%d %H:%M')

        return jsonify({
            'reviews':  rows,
            'total':    total,
            'page':     page,
            'pages':    (total + per_page - 1) // per_page,
        })
    except Exception as e:
        logger.error(e)
        return jsonify({'error': 'Could not load history.'}), 500


# ── HEALTH CHECK ────────────────────────────

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'model_loaded': model is not None})


# ══════════════════════════════════════════════

if __name__ == '__main__':
    app.run(debug=True, port=5000)
