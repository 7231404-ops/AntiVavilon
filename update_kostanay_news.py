import os
import re
import urllib.request
import urllib.parse

web_dir = os.path.expanduser('~/AntiVavilon/web')
os.makedirs(web_dir, exist_ok=True)
target_file = os.path.join(web_dir, '03_news_kostanay_ru.mp3')

text = (
    "Доброе утро, Костанай! В эфире Радио-102. "
    "Сегодня понедельник, двадцать восьмое сентября две тысячи двадцать шестого года. "
    "В городе ясное, бодрящее утро, пять градусов тепла. "
    "Днём воздух прогреется до плюс пятнадцати, малооблачно и без осадков. "
    "Городские магистрали свободны, общественный транспорт работает штатно. "
    "Костанайский железнодорожный узел и депо ТЧ-20 обеспечивают движение строго по графику. "
    "Всем бригадам на линии — ясного пути, высокой бдительности и безопасного рейса!"
)

# Деление на фразы по знакам препинания для исключения HTTP 400
parts = [p.strip() for p in re.split(r'(?<=[.!?])\s+', text) if p.strip()]

headers = {'User-Agent': 'Mozilla/5.0'}
combined_audio = bytearray()

print(f"Синтез {len(parts)} аудио-фрагментов...")

for i, part in enumerate(parts, 1):
    url = "https://translate.google.com/translate_tts?ie=UTF-8&tl=ru&client=tw-ob&q=" + urllib.parse.quote(part)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            combined_audio.extend(resp.read())
    except Exception as e:
        print(f"Ошибка фрагмента {i}: {e}")

if combined_audio:
    with open(target_file, 'wb') as f:
        f.write(combined_audio)
    print(f"✅ Файл обновлён: {target_file}")
    print(f"Размер: {os.path.getsize(target_file)} байт")
else:
    print("Ошибка: аудиофайл не сформирован.")
