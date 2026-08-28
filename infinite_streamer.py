#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import json
import glob
import random
import http.server
import socketserver
from urllib.parse import urlparse

BASE_DIR = "/data/data/com.termux/files/home/radio_content"
CONFIG_FILE = os.path.join(BASE_DIR, "playlist_config.json")
MUSIC_DIR = os.path.join(BASE_DIR, "music")
PORT = 50000

socketserver.TCPServer.allow_reuse_address = True

def load_config():
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except:
        return {"music": {"folder": "music", "weight": 80, "interval": 1}}

def get_files(directory):
    files = glob.glob(os.path.join(directory, "*.mp3"))
    random.shuffle(files)
    return files

def read_command():
    cmd_path = os.path.join(BASE_DIR, "commands.txt")
    try:
        with open(cmd_path, 'r') as f:
            cmd = f.read().strip()
            return cmd
    except:
        return None

def clear_command():
    cmd_path = os.path.join(BASE_DIR, "commands.txt")
    try:
        open(cmd_path, 'w').close()
    except:
        pass

def generate_stream():
    config = load_config()
    intervals = {v['folder']: v['interval'] for v in config.values()}
    folder_map = {v['folder']: v['folder'] for v in config.values()}

    music = get_files(MUSIC_DIR)
    other = {}
    for key, val in config.items():
        if key != 'music':
            other[key] = get_files(os.path.join(BASE_DIR, val['folder']))

    counter = 0
    while True:
        cmd = read_command()
        if cmd == "skip":
            clear_command()
            print("⏭️ Пропуск трека")
            time.sleep(0.5)
            continue
        if cmd == "pause":
            clear_command()
            print("⏸️ Пауза (ожидание команды resume)")
            while read_command() != "resume":
                time.sleep(1)
            clear_command()
            print("▶️ Возобновление")
            continue

        if not music:
            time.sleep(1)
            music = get_files(MUSIC_DIR)
            continue

        # Обычный трек
        track = random.choice(music)
        music.remove(track)
        if not music:
            music = get_files(MUSIC_DIR)
        yield track
        counter += 1

        # Вставки по интервалам
        for key, val in config.items():
            if key == 'music':
                continue
            if counter % intervals.get(val['folder'], 10) == 0:
                files = get_files(os.path.join(BASE_DIR, val['folder']))
                if files:
                    yield random.choice(files)

        time.sleep(1)

class StreamingHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/stream':
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            for filepath in generate_stream():
                try:
                    with open(filepath, 'rb') as f:
                        while True:
                            chunk = f.read(8192)
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            self.wfile.flush()
                    print(f"✅ Отыграл: {os.path.basename(filepath)}")
                except (BrokenPipeError, ConnectionResetError):
                    print("🔌 Клиент отключился")
                    break
                except Exception as e:
                    print(f"❌ Ошибка {filepath}: {e}")
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not Found')

    def log_message(self, format, *args):
        pass

if __name__ == '__main__':
    print(f"🎵 Радио-сервер с умным плейлистом запущен на порту {PORT}")
    print(f"📂 Конфиг: {CONFIG_FILE}")
    with socketserver.TCPServer(("0.0.0.0", PORT), StreamingHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n⏹ Сервер остановлен")
