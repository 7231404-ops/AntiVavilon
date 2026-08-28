#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import glob
import random
import http.server
import socketserver
from urllib.parse import urlparse

# ========== НАСТРОЙКИ ==========
BASE_DIR = "/data/data/com.termux/files/home/radio_content"
MUSIC_DIR   = os.path.join(BASE_DIR, "music")
JINGLES_DIR = os.path.join(BASE_DIR, "jingles")
ADS_DIR     = os.path.join(BASE_DIR, "ads")
SHOWS_DIR   = os.path.join(BASE_DIR, "shows")

GAP = 0.5          # пауза между треками (сек)
AD_INTERVAL = 4    # реклама каждые N песен
JINGLE_INTERVAL = 2 # джингл каждые N песен
SHOW_INTERVAL = 10  # шоу каждые N песен (условно)

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========
def get_files(directory):
    """Возвращает список MP3-файлов в папке (перемешанный)."""
    files = glob.glob(os.path.join(directory, "*.mp3"))
    random.shuffle(files)
    return files

def get_smart_playlist():
    """Бесконечный генератор с умной ротацией."""
    music = get_files(MUSIC_DIR)
    jingles = get_files(JINGLES_DIR)
    ads = get_files(ADS_DIR)
    shows = get_files(SHOWS_DIR)

    music_counter = 0
    while True:
        # Основной трек – музыка
        if not music:
            print("⚠️ Нет музыки в папке music/! Ждём...")
            time.sleep(5)
            continue

        # Выбираем случайный трек из музыки (не повторять подряд)
        if len(music) > 1:
            track = random.choice(music)
            # Удаляем, чтобы не повторялся, пока не кончатся
            music.remove(track)
            if not music:
                music = get_files(MUSIC_DIR)  # перезаполняем
            yield track
        else:
            yield music[0]

        music_counter += 1

        # Вставка джингла
        if music_counter % JINGLE_INTERVAL == 0 and jingles:
            yield random.choice(jingles)

        # Вставка рекламы
        if music_counter % AD_INTERVAL == 0 and ads:
            yield random.choice(ads)

        # Вставка шоу (большой блок)
        if music_counter % SHOW_INTERVAL == 0 and shows:
            yield random.choice(shows)

        time.sleep(GAP)

# ========== ГЕНЕРАТОР ПОТОКА ==========
def generate_stream():
    """Читает файлы и отдаёт их содержимое."""
    for filepath in get_smart_playlist():
        if not os.path.exists(filepath):
            print(f"⚠️ Файл не найден: {filepath}, пропускаем")
            continue
        try:
            with open(filepath, 'rb') as f:
                data = f.read()
                yield data
            print(f"✅ Отыграл: {os.path.basename(filepath)}")
        except Exception as e:
            print(f"❌ Ошибка при чтении {filepath}: {e}")

# ========== HTTP-СЕРВЕР ==========
class StreamingHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/stream':
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'close')
            self.end_headers()
            for chunk in generate_stream():
                self.wfile.write(chunk)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'Not Found')

    def log_message(self, format, *args):
        pass

# ========== ЗАПУСК ==========
if __name__ == '__main__':
    PORT = 5000
    print(f"🎵 Радио-сервер с умным плейлистом запущен на порту {PORT}")
    print(f"📂 Папки: music, jingles, ads, shows в {BASE_DIR}")
    print("Для остановки нажмите Ctrl+C")
    with socketserver.TCPServer(("0.0.0.0", PORT), StreamingHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n⏹ Сервер остановлен")
