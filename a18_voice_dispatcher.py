#!/usr/bin/env python3
import os
import sys
import json
import sqlite3
import datetime
import subprocess
import asyncio
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "mustang_depot.db"
PIPELINE_PATH = DATA_DIR / "pipeline.json"
OUTPUT_WAV = DATA_DIR / "dispatch_report.wav"

def get_system_metrics() -> dict:
    metrics = {
        "deals_active": 0,
        "wal_size_mb": 0.0,
        "status": "ШТАТНО"
    }
    
    if DB_PATH.exists():
        try:
            conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
            cur = conn.cursor()
            cur.execute("SELECT count(*) FROM sqlite_master WHERE type='table';")
            metrics["tables_count"] = cur.fetchone()[0]
            conn.close()
        except Exception:
            metrics["status"] = "БД_ЧТЕНИЕ"

    wal_file = DATA_DIR / "mustang_depot.db-wal"
    if wal_file.exists():
        metrics["wal_size_mb"] = round(wal_file.stat().st_size / (1024 * 1024), 2)
        if metrics["wal_size_mb"] > 10.0:
            metrics["status"] = "ВНИМАНИЕ_WAL"

    if PIPELINE_PATH.exists():
        try:
            with open(PIPELINE_PATH, "r", encoding="utf-8") as f:
                pdata = json.load(f)
                metrics["deals_active"] = len(pdata.get("deals", []))
        except Exception:
            metrics["deals_active"] = 0

    return metrics

def build_spoken_text(metrics: dict) -> str:
    now = datetime.datetime.now().strftime("%H:%M")
    return (
        f"Докладывает автономный диспетчер А18. Время {now}. "
        f"Общий статус узла: {metrics['status']}. "
        f"Активных сделок в воронке: {metrics.get('deals_active', 0)}. "
        f"Размер журнала базы данных: {metrics['wal_size_mb']} мегабайт. "
        f"Контроль контура обеспечен."
    )

async def generate_neural_audio(text: str, out_wav: Path) -> bool:
    try:
        import edge_tts
        communicate = edge_tts.Communicate(text, "ru-RU-DmitryNeural")
        await asyncio.wait_for(communicate.save(str(out_wav)), timeout=10.0)
        return out_wav.exists() and out_wav.stat().st_size > 1000
    except Exception:
        return False

def synthesize(text: str, out_wav: Path):
    # 1. Прямой голос в динамик телефона (человеческий голос Android)
    try:
        subprocess.run(["termux-tts-speak", "-l", "ru-RU", text], check=True)
        print("[OK] Озвучено в динамик через Android TTS")
    except Exception as e:
        print(f"[WARN] termux-tts-speak: {e}")

    # 2. Асинхронная сборка студийного аудиофайла через Python API edge-tts
    success = asyncio.run(generate_neural_audio(text, out_wav))
    if success:
        print(f"[OK] Студийный файл сохранен: {out_wav} ({out_wav.stat().st_size} байт)")
        return

    # 3. Аварийный сборщик файла, если сеть полностью недоступна
    try:
        subprocess.run(["espeak", "-v", "ru", "-w", str(out_wav), text], check=True)
        print(f"[FALLBACK] Файл сохранен через локальный espeak: {out_wav.stat().st_size} байт")
    except Exception as e:
        print(f"[ERR] Ошибка сохранения файла: {e}")

def main():
    metrics = get_system_metrics()
    text = build_spoken_text(metrics)
    print(f"[A18 DISPATCH] Рапорт:\n{text}")
    synthesize(text, OUTPUT_WAV)

if __name__ == "__main__":
    main()
