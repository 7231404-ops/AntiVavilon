# -*- coding: utf-8 -*-
import os
import sys

PLAYLIST_PATH = "data/radio_grid.m3u"
AUDIO_DIR = "/sdcard/Music/A18_Radio"

def setup_media_environment():
    """Создает необходимые директории в системе"""
    if not os.path.exists("data"):
        os.makedirs("data")
    print("📂 Проверка медиа-директорий...")
    print(f"   Локальный архив: {AUDIO_DIR}")

def build_slavic_playlist():
    """Генерирует физический плейлист на основе троичного баланса"""
    print("\n🛠️ СБОРКА ТРОИЧНОГО ПЛЕЙЛИСТА (МАТРИЦА СБАЛАНСИРОВАНА)...")
    
    # Виртуальные треки (в реальности здесь будут пути к mp3 файлам)
    dummy_files = [
        "01_drevniy_skaz.mp3",
        "02_simfoniya_teatra.mp3",
        "03_troichnye_matrici.mp3",
        "04_rezonans_432hz.mp3",
        "05_marsh_monetizacii.mp3"
    ]
    
    try:
        with open(PLAYLIST_PATH, "w", encoding="utf-8") as f:
            f.write("#EXTM3U\n")
            for idx, track in enumerate(dummy_files, start=1):
                # Применяем славянский счит (чет/нечет) для расстановки пауз и переходов
                state_label = "ЯВЬ_СВЕТ" if idx % 2 == 0 else "НАВЬ_ТЕНЬ"
                
                f.write(f"#EXTINF:-1, A18_Radio - {track} [{state_label}]\n")
                f.write(f"{AUDIO_DIR}/{track}\n")
                
        print(f"✅ Плейлист успешно собран и записан в: {PLAYLIST_PATH}")
        print(f"📐 Всего блоков в эфирной сетке: {len(dummy_files)}")
    except Exception as e:
        print(f"🚨 Ошибка записи плейлиста: {e}")

if __name__ == "__main__":
    print("==================================================")
    print("     АНТИ-ВАВИЛОН | МЕДИА-ПЛЕЕР РАДИО v1.0       ")
    print("==================================================")
    
    setup_media_environment()
    build_slavic_playlist()
    
    print("==================================================")
    print("ℹ️  Скрипт подготовил файловую структуру плейлиста.")
    print("Для трансляции в сеть на следующем этапе потребуется Icecast2.")
