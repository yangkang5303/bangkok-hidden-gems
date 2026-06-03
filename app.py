import os
import json
import re
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()  # Load .env file if present

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, abort, jsonify
)
from flask_basicauth import BasicAuth
import sqlite3

app = Flask(__name__, static_folder='public', static_url_path='/static')

# Configuration from environment variables
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['BASIC_AUTH_USERNAME'] = os.environ.get('BASIC_AUTH_USERNAME', 'admin')
app.config['BASIC_AUTH_PASSWORD'] = os.environ.get('BASIC_AUTH_PASSWORD', 'changeme')

basic_auth = BasicAuth(app)

# Database path from env or default
DATABASE_PATH = os.environ.get('DATABASE_PATH', 'database.db')

# Category definitions with display names and colors
CATEGORIES = {
    'food':       {'name': '美食',     'color': '#ff6347'},
    'cafe':       {'name': '咖啡馆',   'color': '#8b5e3c'},
    'bar':        {'name': '酒吧',     'color': '#9b59b6'},
    'attraction': {'name': '景点',     'color': '#2ecc71'},
    'shopping':   {'name': '购物',     'color': '#3498db'},
    'art':        {'name': '艺术',     'color': '#e67e22'},
    'culture':    {'name': '文化',     'color': '#1abc9c'},
    'nightlife':  {'name': '夜生活',   'color': '#34495e'},
    'other':      {'name': '其他',     'color': '#95a5a6'},
}


# ── Database helpers ───────────────────────────────────────────────

def get_db():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database tables."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()

        # Users table (beta signup)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                phone TEXT,
                notes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Gems table (hidden locations)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gems (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                address TEXT,
                google_maps_url TEXT UNIQUE,
                latitude REAL,
                longitude REAL,
                category TEXT NOT NULL DEFAULT 'other',
                rating REAL DEFAULT 0,
                photos TEXT DEFAULT '[]',
                tags TEXT DEFAULT '[]',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Indexes for performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_gems_category ON gems(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_gems_rating ON gems(rating DESC)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_gems_name ON gems(name)')

        conn.commit()


# ── Google Maps URL parser ────────────────────────────────────────

def parse_google_maps_url(url):
    """
    Parse a Google Maps URL and extract place information.
    Supports: maps.app.goo.gl, goo.gl, maps.google.com/maps/place/*
    Returns (place_id, base_url) or (None, None).
    """
    if not url:
        return None, None

    # Short URL: maps.app.goo.gl/xxx or goo.gl/xxx
    m = re.search(r'(?:maps\.app\.goo\.gl|goo\.gl)/([^/?#]+)', url)
    if m:
        return m.group(1), url

    # Full URL: https://www.google.com/maps/place/...
    m = re.search(r'/place/([^/?#]+)', url)
    if m:
        return m.group(1), url

    # Query parameter style: ?q=...&query=...
    m = re.search(r'[?&](?:q|query)=([^&#]+)', url)
    if m:
        import urllib.parse
        return urllib.parse.unquote_plus(m.group(1)), url

    return None, None


# ── Routes: Public pages ──────────────────────────────────────────

@app.route('/')
def index():
    """Landing page with featured gems."""
    db = get_db()
    # Show 6 random featured gems
    featured = db.execute(
        'SELECT * FROM gems ORDER BY RANDOM() LIMIT 6'
    ).fetchall()
    db.close()

    return render_template('index.html', featured=featured, categories=CATEGORIES)


@app.route('/gems')
def browse():
    """Browse all gems with search and category filter."""
    query = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()

    db = get_db()

    # Build WHERE clause
    conditions = []
    params = {}

    if query:
        conditions.append('(name LIKE :q1 OR description LIKE :q2)')
        like_query = f'%{query}%'
        params['q1'] = like_query
        params['q2'] = like_query

    if category and category in CATEGORIES:
        conditions.append('category = :cat')
        params['cat'] = category

    where_clause = ''
    if conditions:
        where_clause = 'WHERE ' + ' AND '.join(conditions)

    # Fetch gems ordered by rating desc, then newest first
    sql = f'SELECT * FROM gems {where_clause} ORDER BY rating DESC, id DESC'
    gems = db.execute(sql, params).fetchall()

    all_categories = request.args.getlist('category')  # for multi-select state
    db.close()

    return render_template(
        'browse.html',
        gems=gems,
        query=query,
        category=category if category else None,
        categories=CATEGORIES
    )


@app.route('/gem/<int:gem_id>')
def gem_detail(gem_id):
    """Detail page for a single gem."""
    db = get_db()
    gem = db.execute('SELECT * FROM gems WHERE id = ?', (gem_id,)).fetchone()

    if not gem:
        abort(404)

    # Parse JSON fields
    photos = json.loads(gem['photos']) if gem['photos'] else []
    tags = json.loads(gem['tags']) if gem['tags'] else []

    # Get similar gems (same category, excluding current)
    similar = db.execute(
        'SELECT * FROM gems WHERE category = ? AND id != ? ORDER BY rating DESC LIMIT 4',
        (gem['category'], gem_id)
    ).fetchall()

    db.close()

    return render_template(
        'gem_detail.html',
        gem=gem,
        photos=photos,
        tags=tags,
        similar=similar,
        categories=CATEGORIES
    )


@app.route('/submit', methods=['GET', 'POST'])
def submit():
    """Submit a new hidden gem."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        address = request.form.get('address', '').strip()
        google_maps_url = request.form.get('google_maps_url', '').strip()
        category = request.form.get('category', 'other').strip()
        rating_str = request.form.get('rating', '0').strip()
        photos_json = request.form.get('photos', '[]').strip()
        tags_json = request.form.get('tags', '[]').strip()

        # Validation
        if not name:
            flash('地点名称是必填的。', 'error')
            return render_template('submit.html', error='地点名称不能为空'), 400

        if category not in CATEGORIES:
            flash(f'无效的分类：{category}', 'error')
            return render_template('submit.html', error='请选择有效分类'), 400

        try:
            rating = float(rating_str) if rating_str else 0.0
            rating = min(max(rating, 0), 5)  # Clamp to [0, 5]
        except ValueError:
            rating = 0.0

        db = get_db()
        try:
            db.execute(
                '''INSERT INTO gems (name, description, address, google_maps_url,
                     latitude, longitude, category, rating, photos, tags)
                   VALUES (?, ?, ?, ?, NULL, NULL, ?, ?, ?, ?)''',
                (name, description, address, google_maps_url or None,
                 category, rating, photos_json, tags_json)
            )
            db.commit()
        finally:
            db.close()

        flash(f'感谢提交 "{name}"！它已立即上线展示。', 'success')
        return redirect(url_for('index'))

    return render_template('submit.html', categories=CATEGORIES)


# ── Routes: Beta signup (existing) ────────────────────────────────

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Beta signup form."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        notes = request.form.get('notes', '').strip()

        # Email validation
        if not email or not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            flash('请输入有效的邮箱地址。', 'error')
            return render_template('signup.html', error='无效的邮箱地址'), 400

        db = get_db()
        try:
            db.execute(
                'INSERT INTO users (email, phone, notes) VALUES (?, ?, ?)',
                (email, phone or None, notes or None)
            )
            db.commit()
        finally:
            db.close()

        flash('注册成功！我们会在 Beta 上线时通知你。', 'success')
        return redirect(url_for('thank_you'))

    return render_template('signup.html')


@app.route('/submit-thank-you')
def thank_you():
    """Thank you page after signup."""
    return render_template('submit_thankyou.html')


# ── Routes: Admin (BasicAuth protected) ───────────────────────────

@app.route('/admin')
@basic_auth.required
def admin():
    """Admin panel — view users and manage gems."""
    db = get_db()

    # Fetch users
    users = db.execute('SELECT * FROM users ORDER BY created_at DESC').fetchall()

    # Fetch all gems for management
    gems = db.execute('SELECT * FROM gems ORDER BY created_at DESC').fetchall()

    # Handle delete action
    if request.method == 'GET' and 'delete_gem' in request.args:
        gem_id = request.args.get('delete_gem', type=int)
        db.execute('DELETE FROM gems WHERE id = ?', (gem_id,))
        db.commit()
        flash(f'地点 #{gem_id} 已删除。', 'success')
        return redirect(url_for('admin'))

    # Handle update action
    if request.method == 'POST' and 'update_gem' in request.form:
        gem_id = request.form.get('gem_id', type=int)
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        address = request.form.get('address', '').strip()
        category = request.form.get('category', 'other').strip()

        if name:
            db.execute(
                '''UPDATE gems SET name=?, description=?, address=?,
                   category=?, updated_at=CURRENT_TIMESTAMP WHERE id=?''',
                (name, description or None, address or None, category, gem_id)
            )
            db.commit()
            flash(f'地点 #{gem_id} 已更新。', 'success')

    # Fetch counts for dashboard
    total_gems = db.execute('SELECT COUNT(*) as cnt FROM gems').fetchone()['cnt']
    total_users = db.execute('SELECT COUNT(*) as cnt FROM users').fetchone()['cnt']

    gem_stats = {}
    for key in CATEGORIES:
        row = db.execute(
            'SELECT COUNT(*) as cnt FROM gems WHERE category = ?', (key,)
        ).fetchone()
        gem_stats[key] = row['cnt']

    db.close()

    return render_template(
        'admin.html',
        users=users,
        gems=gems,
        total_gems=total_gems,
        total_users=total_users,
        gem_stats=gem_stats,
        categories=CATEGORIES
    )


# ── API endpoint: get gem by ID (for AJAX) ────────────────────────

@app.route('/api/gem/<int:gem_id>')
def api_gem(gem_id):
    """JSON API for a single gem."""
    db = get_db()
    gem = db.execute('SELECT * FROM gems WHERE id = ?', (gem_id,)).fetchone()
    db.close()

    if not gem:
        return jsonify({'error': 'Not found'}), 404

    result = dict(gem)
    result['photos'] = json.loads(gem['photos']) if gem['photos'] else []
    result['tags'] = json.loads(gem['tags']) if gem['tags'] else []
    return jsonify(result)


# ── Error handlers ────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template('index.html', featured=[]), 404


@app.errorhandler(500)
def internal_error(e):
    flash('服务器内部错误，请稍后再试。', 'error')
    return redirect(url_for('index'))


# ── Entry point ───────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
