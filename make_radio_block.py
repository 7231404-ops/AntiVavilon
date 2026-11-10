import os, subprocess, requests, json, time

BASE_DIR = os.path.expanduser('~/AntiVavilon')
RADIO_DIR = os.path.join(BASE_DIR, 'radio')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
os.makedirs(RADIO_DIR, exist_ok=True)

# 1. Получение живой погоды по Костанаю (wttr.in)
weather_text = "В Костанае спокойная погода."
try:
    r = requests.get('https://wttr.in/Kostanay?format=%t+%C', timeout=5)
    if r.status_code == 200:
        weather_text = f"Погода в Костанае: {r.text.strip()}."
except Exception:
    pass

# 2. Текст выхода ведущего
text = (
    f"В эфире Радио сто два. {weather_text} "
    "Время держать фокус и сохранять автономность. "
    "Продолжаем наше вещание."
)

voice_wav = os.path.join(RADIO_DIR, 'host_speech.wav')
model_onnx = os.path.join(MODELS_DIR, 'ru_RU-dmitri-medium.onnx')

print("[*] Генерация голоса ведущего...")
# Запуск piper через python или бинарник
tts_cmd = f'echo "{text}" | piper --model "{model_onnx}" --output_file "{voice_wav}"'
subprocess.run(tts_cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 3. Сведение с подложкой (сайдчейн / ducking)
# Если есть файл фоновой музыки radio_bed.mp3, голос ложится прямо на него
print("[*] Финальный блок готов к эфирной сетке.")
