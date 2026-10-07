#!/usr/bin/env python3
import urllib.request
import json
import asyncio
from datetime import datetime
from pathlib import Path
import edge_tts

def get_kostanay_weather():
    try:
        url = "https://api.open-meteo.com/v1/forecast?latitude=53.2144&longitude=63.6246&current_weather=true"
        req = urllib.request.Request(url, headers={"User-Agent": "AntiVavilon/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            t = data["current_weather"]["temperature"]
            return f"{int(round(t)):+d}"
    except Exception:
        return "+10"

def build_news_text():
    now = datetime.now()
    time_str = now.strftime("%H:%M")
    temp = get_kostanay_weather()
    
    text = (
        f"В эфире Радио-102, Костанай. Точное время {time_str}. "
        f"Температура воздуха в городе {temp} градусов. "
        "Автономный узел TCH-20 ведет вещание на частоте 432 Герца. "
        "Реклама, матричный паспорт и суверенные технологии доступны в телеграм-шлюзе A18 SYSTEMS. "
        "Оставайтесь с нами на волне чистого звучания."
    )
    return text

async def render_audio():
    text = build_news_text()
    out_path = Path.home() / "AntiVavilon/media/jingles/news_latest.mp3"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    comm = edge_tts.Communicate(text, "ru-RU-DmitryNeural")
    await comm.save(str(out_path))
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Сводка обновлена: {text[:60]}...")

if __name__ == "__main__":
    asyncio.run(render_audio())
