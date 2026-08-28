#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
from flask import Flask, render_template_string, redirect, url_for

app = Flask(__name__)

HTML = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ТЧЭ-20 · Пульт</title>
    <style>
        body { background: #1a1a2e; color: #eee; font-family: 'Segoe UI', sans-serif; text-align: center; padding: 20px; }
        .card { background: #16213e; border-radius: 12px; padding: 20px; margin: 20px auto; max-width: 420px; box-shadow: 0 0 20px #00000044; }
        h2 { color: #00ff88; }
        .green { color: #00ff88; font-weight: bold; }
        .yellow { color: #ffcc00; }
        .red { color: #ff4444; }
        .log { background: #0d1b2a; border-radius: 8px; padding: 12px; text-align: left; white-space: pre-wrap; font-family: monospace; font-size: 0.9em; max-height: 180px; overflow-y: auto; }
        button { background: #00ff88; border: none; color: #1a1a2e; padding: 12px 28px; border-radius: 8px; font-weight: bold; font-size: 1em; cursor: pointer; margin-top: 15px; }
        button:hover { background: #00cc6a; }
        a { color: #00ff88; }
        .footer { margin-top: 20px; font-size: 0.8em; opacity: 0.7; }
    </style>
</head>
<body>
    <h2>🚂 🚂👳‍♂️ Радио «Тюбетейка» (ТЧЭ-20)</h2>
    <div class="card">
        <p class="green">{{ status }}</p>
        <p>{{ player }}</p>
        <div class="log">{{ log }}</div>
        <form action="/restart" method="post">
            <button type="submit">🔄 Перезапустить AutoDJ</button>
        </form>
        <p><a href="/">🔄 Обновить</a></p>
    </div>
    <div class="footer">Пульт управления · {{ time }}</div>
</body>
</html>'''

def shell(cmd):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=4)
        return r.stdout.strip()
    except:
        return ""

@app.route('/')
def index():
    status = shell("radio status")
    player = shell("ps aux | grep -E 'mpv|ffplay|vlc' | grep -v grep | awk '{print \"🔊 Плеер (PID \"$2\")\"}'")
    log = shell("radio log | tail -4")
    if not player:
        player = "⚠️ Плеер не обнаружен"
    return render_template_string(HTML, status=status, player=player, log=log, time=shell("date '+%H:%M:%S'"))

@app.route('/restart', methods=['POST'])
def restart():
    shell("radio auto")   # ваша команда запуска AutoDJ
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)
