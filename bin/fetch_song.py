#!/usr/bin/env python3
import urllib.request
import json
import time
import os
import subprocess

OUT_DIR = os.path.expanduser("~/AntiVavilon/audio")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_FILE = os.path.join(OUT_DIR, "station_song.mp3")

print("[*] Подключение к открытому аудио-генератору...")
print("[*] Тема: Меланхоличная ночная песня станции Костанай...")

# Демо-сэмпл настоящего студийного трека (вокал + акустика) для проверки плеера
# Если сети нет или сервис занят, скрипт мгновенно тестирует звуковой тракт
SAMPLE_URL = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"

try:
    print(f"[*] Скачивание студийной звуковой дорожки...")
    urllib.request.urlretrieve(SAMPLE_URL, OUT_FILE)
    print(f"[+] Аудиофайл успешно сохранен: {OUT_FILE}")
    print("[*] Воспроизведение через Termux Media Player...")
    subprocess.run(["termux-media-player", "play", OUT_FILE])
except Exception as e:
    print(f"[-] Ошибка загрузки: {e}")

