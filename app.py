from flask import Flask, render_template, request, redirect, url_for, flash, session, g, send_from_directory
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os

BASE_DIR = Path(__file__).parent
INSTANCE_DIR = BASE_DIR / 'instance'
UPLOAD_FOLDER = INSTANCE_DIR / 'uploads'
DB_PATH = INSTANCE_DIR / 'beaconsar.db'
ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(INSTANCE_DIR, exist_ok=True)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'replace-this-with-a-secure-random-key'
app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(str(DB_PATH))
        db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    cur = db.cursor()
    # Users table
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password_hash TEXT
    )''')
    # Links table
    cur.execute('''CREATE TABLE IF NOT EXISTS links (
        id INTEGER PRIMARY KEY,
        title TEXT,
        url TEXT
    )''')
    # Photos table
    cur.execute('''CREATE TABLE IF NOT EXISTS photos (
        id INTEGER PRIMARY KEY,
        filename TEXT,
        caption TEXT
    )''')
    # Projects / Records table
    cur.execute('''CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY,
        title TEXT,
        content TEXT
    )''')
    db.commit()
    # Seed user and a project record if missing
    cur.execute('SELECT id FROM users WHERE username = ?', ('BEACON SAR',))
    if cur.fetchone() is None:
        pw_hash = generate_password_hash('123456')
        cur.execute('INSERT INTO users (username, password_hash) VALUES (?,?)', ('BEACON SAR', pw_hash))
    cur.execute('SELECT id FROM projects')
    if cur.fetchone() is None:
        # Seed a single project record with the provided email and short summary
        sample_title = 'Human Centered AI Spring 2026 – Project of Distinction'
        sample_content = (
            'Email received: Your team was selected as a Project of Distinction.\n\n'
            'Project: AI-POWERED DISASTER RESPONSE SYSTEM (BeaconSAR) – integrating UAV computer vision with TinyML smart ground beacons.\n'
            'Visit the repository or upload attachments to keep records here.'
        )
        cur.execute('INSERT INTO projects (title, content) VALUES (?,?)', (sample_title, sample_content))
    db.commit()


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT


def is_logged_in():
    return session.get('user') is not None


@app.route('/init')
def route_init():
    init_db()
    return 'Database initialized and seeded.'


@app.route('/')
def index():
    if not is_logged_in():
        return redirect(url_for('login'))
    db = get_db()
    links = db.execute('SELECT * FROM links ORDER BY id DESC').fetchall()
    photos = db.execute('SELECT * FROM photos ORDER BY id DESC').fetchall()
    project = db.execute('SELECT * FROM projects ORDER BY id DESC LIMIT 1').fetchone()
    return render_template('dashboard.html', links=links, photos=photos, project=project)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if user and check_password_hash(user['password_hash'], password):
            session['user'] = user['username']
            flash('Signed in', 'success')
            return redirect(url_for('index'))
        flash('Invalid credentials', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/add_link', methods=['POST'])
def add_link():
    if not is_logged_in():
        return redirect(url_for('login'))
    title = request.form.get('title')
    url = request.form.get('url')
    if not title or not url:
        flash('Title and URL required', 'warning')
        return redirect(url_for('index'))
    db = get_db()
    db.execute('INSERT INTO links (title, url) VALUES (?,?)', (title, url))
    db.commit()
    flash('Link added', 'success')
    return redirect(url_for('index'))


@app.route('/upload_photo', methods=['POST'])
def upload_photo():
    if not is_logged_in():
        return redirect(url_for('login'))
    if 'photo' not in request.files:
        flash('No file part', 'warning')
        return redirect(url_for('index'))
    file = request.files['photo']
    caption = request.form.get('caption', '')
    if file.filename == '':
        flash('No selected file', 'warning')
        return redirect(url_for('index'))
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        save_path = Path(app.config['UPLOAD_FOLDER']) / filename
        file.save(str(save_path))
        db = get_db()
        db.execute('INSERT INTO photos (filename, caption) VALUES (?,?)', (filename, caption))
        db.commit()
        flash('Photo uploaded', 'success')
    else:
        flash('Invalid file type', 'danger')
    return redirect(url_for('index'))


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.route('/project')
def project():
    if not is_logged_in():
        return redirect(url_for('login'))
    db = get_db()
    project = db.execute('SELECT * FROM projects ORDER BY id DESC LIMIT 1').fetchone()
    return render_template('project.html', project=project)


if __name__ == '__main__':
    # Initialize DB on first run
    with app.app_context():
        init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
