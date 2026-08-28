#!/usr/bin/env python3
import datetime
from gtts import gTTS
import os

def create_time_announcement():
    now = datetime.datetime.now()
    time_str = now.strftime("%H:%M")
    hour = now.hour
    
    text = f"Внимание! В эфире Радио Тюбетейка. Точное время: {hour} часов {now.minute} минут."
    
    out_dir = os.path.expanduser("~/AntiVavilon/station_content/ru/jingles")
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(out_dir, "time_now.mp3")
    
    tts = gTTS(text=text, lang='ru')
    tts.save(out_file)
    print(f"⏰ [Тюбетейка-Время] {time_str}")

if __name__ == "__main__":
    create_time_announcement()
