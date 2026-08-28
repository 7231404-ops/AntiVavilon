from flask import Flask, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_PATH = "likes.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                episode_id TEXT NOT NULL,
                count INTEGER DEFAULT 0,
                UNIQUE(episode_id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                episode_id TEXT NOT NULL,
                user_agent TEXT,
                timestamp TEXT
            )
        ''')
        conn.commit()

@app.route('/like', methods=['POST'])
def like():
    data = request.get_json()
    episode_id = data.get('episode_id', 'default')
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('''
            INSERT INTO likes (episode_id, count)
            VALUES (?, 1)
            ON CONFLICT(episode_id) DO UPDATE SET count = count + 1
        ''', (episode_id,))
        conn.commit()
    return jsonify({"status": "ok"})

@app.route('/likes', methods=['GET'])
def get_likes():
    episode_id = request.args.get('episode_id', 'default')
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute('SELECT count FROM likes WHERE episode_id = ?', (episode_id,)).fetchone()
    total = row[0] if row else 0
    return jsonify({"episode_id": episode_id, "likes": total})

@app.route('/listen', methods=['POST'])
def listen():
    data = request.get_json()
    episode_id = data.get('episode_id', 'default')
    user_agent = request.headers.get('User-Agent', 'unknown')
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('INSERT INTO history (episode_id, user_agent, timestamp) VALUES (?, ?, ?)',
                     (episode_id, user_agent, datetime.now().isoformat()))
        conn.commit()
    return jsonify({"status": "ok"})

@app.route('/history', methods=['GET'])
def get_history():
    episode_id = request.args.get('episode_id', 'default')
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute('SELECT timestamp, user_agent FROM history WHERE episode_id = ? ORDER BY timestamp DESC LIMIT 10',
                            (episode_id,)).fetchall()
    return jsonify({"episode_id": episode_id, "history": [{"timestamp": r[0], "user_agent": r[1]} for r in rows]})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5001)

@app.route('/stats', methods=['GET'])
def stats_page():
    with sqlite3.connect(DB_PATH) as conn:
        likes = conn.execute('SELECT SUM(count) FROM likes').fetchone()[0] or 0
        listens = conn.execute('SELECT COUNT(*) FROM history').fetchone()[0] or 0
    return f"""
    <html>
    <head><title>A18 Статистика</title></head>
    <body style="font-family:sans-serif;background:#0b0f1a;color:#e0e0e0;padding:20px;">
        <h1>📊 A18.radio — Статистика</h1>
        <p>❤️ Всего лайков: {likes}</p>
        <p>🎧 Всего прослушиваний: {listens}</p>
        <hr>
        <p><a href="https://a18-radio.surge.sh" style="color:#fbc02d;">Вернуться к плееру</a></p>
    </body>
    </html>
    """
