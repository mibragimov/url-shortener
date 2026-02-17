from flask import Flask, render_template, request, redirect, jsonify, abort
import sqlite3
import string
import random
from datetime import datetime

app = Flask(__name__)
DB_NAME = "shortener.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS urls
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  short_code TEXT UNIQUE,
                  original_url TEXT NOT NULL,
                  clicks INTEGER DEFAULT 0,
                  created_at TEXT)''')
    conn.commit()
    conn.close()

init_db()

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

@app.route('/')
def index():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM urls ORDER BY created_at DESC LIMIT 50")
    urls = c.fetchall()
    conn.close()
    return render_template('index.html', urls=urls)

@app.route('/shorten', methods=['POST'])
def shorten():
    original_url = request.form.get('url', '').strip()
    if not original_url:
        return render_template('index.html', error="URL required", urls=[])
    
    if not original_url.startswith(('http://', 'https://')):
        original_url = 'https://' + original_url
    
    conn = get_db()
    c = conn.cursor()
    
    # Check if URL already exists
    c.execute("SELECT short_code FROM urls WHERE original_url = ?", (original_url,))
    existing = c.fetchone()
    
    if existing:
        short_code = existing['short_code']
    else:
        short_code = generate_code()
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        c.execute("INSERT INTO urls (short_code, original_url, created_at) VALUES (?, ?, ?)",
                  (short_code, original_url, created_at))
        conn.commit()
    
    conn.close()
    
    short_url = request.host_url + short_code
    return render_template('index.html', short_url=short_url, original_url=original_url)

@app.route('/<short_code>')
def redirect_to_url(short_code):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT original_url, clicks FROM urls WHERE short_code = ?", (short_code,))
    url = c.fetchone()
    
    if url:
        c.execute("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (short_code,))
        conn.commit()
        conn.close()
        return redirect(url['original_url'])
    
    conn.close()
    abort(404)

@app.route('/api/shorten', methods=['POST'])
def api_shorten():
    data = request.get_json()
    original_url = data.get('url', '').strip()
    
    if not original_url:
        return jsonify({'error': 'URL required'}), 400
    
    if not original_url.startswith(('http://', 'https://')):
        original_url = 'https://' + original_url
    
    conn = get_db()
    c = conn.cursor()
    
    c.execute("SELECT short_code FROM urls WHERE original_url = ?", (original_url,))
    existing = c.fetchone()
    
    if existing:
        short_code = existing['short_code']
    else:
        short_code = generate_code()
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        c.execute("INSERT INTO urls (short_code, original_url, created_at) VALUES (?, ?, ?)",
                  (short_code, original_url, created_at))
        conn.commit()
    
    conn.close()
    
    return jsonify({
        'short_code': short_code,
        'short_url': request.host_url + short_code,
        'original_url': original_url
    })

@app.route('/api/urls')
def api_urls():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM urls ORDER BY clicks DESC LIMIT 100")
    urls = c.fetchall()
    conn.close()
    return jsonify([dict(row) for row in urls])

@app.route('/<short_code>/stats')
def stats(short_code):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM urls WHERE short_code = ?", (short_code,))
    url = c.fetchone()
    conn.close()
    
    if not url:
        abort(404)
    
    return render_template('stats.html', url=dict(url))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
