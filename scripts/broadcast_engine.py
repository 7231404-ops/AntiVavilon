#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import glob
import random
import subprocess
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, ThreadingHTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

BASE_DIR = Path.home() / "AntiVavilon"
RADIO_DIR = BASE_DIR / "media" / "radio"
JINGLES_DIR = RADIO_DIR / "jingles"
TRACK_COUNTER = 0

def get_current_block():
    h = datetime.now().hour
    if 6 <= h < 11:
        return "morning"
    elif 11 <= h < 17:
        return "day"
    elif 17 <= h < 21:
        return "evening"
    else:
        return "night"

def get_next_track():
    global TRACK_COUNTER
    TRACK_COUNTER += 1
    
    # Каждые 3 трека выдаем отбивку/манифест
    if TRACK_COUNTER % 3 == 0:
        jingles = list(JINGLES_DIR.glob("*.mp3"))
        if jingles:
            print("[RADIO] Выдача джингла / манифеста в эфир")
            return str(random.choice(jingles))
            
    block = get_current_block()
    folder = RADIO_DIR / block
    files = list(folder.glob("*.mp3")) + list(folder.glob("*.ogg"))
    
    if files:
        choice = str(random.choice(files))
        print(f"[RADIO] Слот [{block.upper()}]: {Path(choice).name}")
        return choice
        
    fallback = list((BASE_DIR / "media" / "music").glob("*.mp3"))
    if fallback:
        return str(random.choice(fallback))
    return None

class StreamHandler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.send_response(200)
        self.send_header('Content-Type', 'audio/mpeg')
        self.send_header('Cache-Control', 'no-cache, no-store')
        self.send_header('Connection', 'keep-alive')
        self.end_headers()

    def do_HEAD(self):
        if self.path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-cache, no-store")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        if self.path == "/stream":
            try:
                self.send_response(200)
                self.send_header("Content-Type", "audio/mpeg")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Cache-Control", "no-cache, no-store")
                self.send_header("Connection", "keep-alive")
                self.end_headers()

                while True:
                    track = get_next_track()
                    if not track or not os.path.exists(track):
                        time.sleep(1)
                        continue
                    
                    with open(track, "rb") as f:
                        while True:
                            chunk = f.read(16384)
                            if not chunk:
                                break
                            try:
                                self.wfile.write(chunk)
                                self.wfile.flush()
                            except (BrokenPipeError, ConnectionResetError):
                                return
            except Exception as e:
                print(f"[STREAM ERROR] {e}")
                return
def main():
    server = ThreadingHTTPServer(('0.0.0.0', 8088), StreamHandler)
    print("[*] Радио-102 (Антивавилон Сетка Эфира) поднята на :8088")
    server.serve_forever()

if __name__ == '__main__':
    main()
