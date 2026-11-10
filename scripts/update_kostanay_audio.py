#!/usr/bin/env python3
import os, re, time, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

sys.path.insert(0, os.path.expanduser('~/AntiVavilon/scripts'))
from parse_kostanay_news import get_news_phrase

BASE_DIR = os.path.expanduser("~/AntiVavilon")
AUDIO_DIR = os.path.join(BASE_DIR, "content/audio")
OUTPUT_MP3 = os.path.join(AUDIO_DIR, "03_news_kostanay_ru.mp3")
os.makedirs(AUDIO_DIR, exist_ok=True)

RK_HOLIDAYS = {
    (1, 1): "Новый год", (1, 2): "Новый год",
    (3, 8): "Международный женский день",
    (3, 21): "Наурыз мейрамы", (3, 22): "Наурыз мейрамы", (3, 23): "Наурыз мейрамы",
    (5, 1): "День единства народа Казахстана",
    (5, 7): "День защитника Отечества",
    (5, 9): "День Победы",
    (7, 6): "День столицы",
    (8, 30): "День Конституции",
    (10, 25): "День Республики",
    (12, 16): "День Независимости",
}


def get_holiday(dt=None):
    dt = dt or datetime.now()
    return RK_HOLIDAYS.get((dt.month, dt.day))


def get_currency():
    try:
        req = urllib.request.Request(
            "https://nationalbank.kz/rss/rates_all.xml",
            headers={"User-Agent": "Mozilla/5.0 (Android; Mobile)"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        rates = {}
        for item in root.iter("item"):
            title = item.findtext("title", "").strip()
            desc = item.findtext("description", "").strip()
            if title in ("USD", "EUR", "RUB"):
                try:
                    rates[title] = float(desc)
                except ValueError:
                    pass
        return rates
    except Exception as e:
        print(f"[!] Currency error: {e}")
        return {}


def build_broadcast_text():
    parts = []
    hour = datetime.now().hour
    if 5 <= hour < 12:
        parts.append("Доброе утро, Костанай!")
    elif 12 <= hour < 18:
        parts.append("Добрый день, друзья!")
    else:
        parts.append("Добрый вечер, Костанай!")

    parts.append("В эфире сводка погоды, курсов валют и городских новостей.")

    holiday = get_holiday()
    if holiday:
        parts.append(f"Сегодня — {holiday}. Поздравляем всех жителей города!")

    parts.append(
        "Сегодня в городе переменная облачность, без существенных осадков. "
        "Утром от одного до трех градусов тепла, днем воздух прогреется до плюс девяти. "
        "Ветер северо-западный, умеренный, четыре восемь метров в секунду."
    )

    rates = get_currency()
    if rates:
        cur = "Курс Национального банка:"
        if "USD" in rates:
            usd = rates["USD"]
            cur += f" доллар — {int(usd)} тенге {int((usd % 1) * 100)} тиын,"
        if "EUR" in rates:
            eur = rates["EUR"]
            cur += f" евро — {int(eur)} тенге {int((eur % 1) * 100)} тиын,"
        if "RUB" in rates:
            rub = rates["RUB"]
            cur += f" российский рубль — {int(rub)} тенге {int((rub % 1) * 100)} тиын."
        parts.append(cur)

    # RSS-новости
    try:
        news_phrase = get_news_phrase()
        if news_phrase:
            parts.append(news_phrase)
            print(f"[+] RSS добавлены: {len(news_phrase)} симв.")
        else:
            print("[*] RSS недоступны, пропускаем")
    except Exception as e:
        print(f"[!] RSS ошибка: {e}")

    parts.append(
        "В городе продолжается осенняя уборка листвы, консервация фонтанов и наладка "
        "гидравлических режимов отопления. Водителям напоминают о сезонной смене шин. "
        "Учебные заведения завершают первую четверть перед каникулами."
    )
    parts.append("Продуктивного дня и теплой осени!")

    return " ".join(parts)


def split_text(text, max_len=90):
    sentences = re.split(r'([.!?]+)', text)
    chunks = []
    current = ""
    for i in range(0, len(sentences), 2):
        s = sentences[i].strip()
        p = sentences[i+1] if i+1 < len(sentences) else ""
        part = (s + p).strip()
        if not part:
            continue
        if len(current) + len(part) + 1 <= max_len:
            current = f"{current} {part}".strip()
        else:
            if current:
                chunks.append(current)
            if len(part) > max_len:
                words = part.split()
                sub = ""
                for w in words:
                    if len(sub) + len(w) + 1 <= max_len:
                        sub = f"{sub} {w}".strip()
                    else:
                        chunks.append(sub)
                        sub = w
                current = sub
            else:
                current = part
    if current:
        chunks.append(current)
    return chunks


def fetch_chunk_translate_tts(chunk, timeout=20, retries=3):
    q = urllib.parse.quote(chunk)
    url = f"https://translate.google.com/translate_tts?ie=UTF-8&q={q}&tl=ru&client=tw-ob"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Android; Mobile)"})
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as e:
            print(f"  [!] translate_tts попытка {attempt}: {e}")
            if attempt < retries:
                time.sleep(2.0 * attempt)
    return None


def fetch_remaining_gtts(chunks_list, tmp_prefix="/tmp/kostanay_tts_"):
    """Fallback: gTTS для оставшихся чанков"""
    try:
        from gtts import gTTS
    except ImportError:
        print("[!] gTTS не установлен: pip install gtts")
        return b""

    result = bytearray()
    for idx, chunk in enumerate(chunks_list):
        tmp = f"{tmp_prefix}{idx}.mp3"
        try:
            gTTS(text=chunk, lang='ru').save(tmp)
            with open(tmp, "rb") as f:
                result.extend(f.read())
            os.unlink(tmp)
            print(f"  [gTTS] чанк {idx+1}/{len(chunks_list)} OK")
        except Exception as e:
            print(f"  [gTTS] чанк {idx+1} ошибка: {e}")
            return b""
        time.sleep(0.5)
    return bytes(result)


def main():
    text = build_broadcast_text()
    print(f"[*] Текст: {text[:150]}...")
    chunks = split_text(text)
    print(f"[*] Фрагментов: {len(chunks)}")

    audio_data = bytearray()

    for i, chunk in enumerate(chunks, 1):
        data = fetch_chunk_translate_tts(chunk)
        if data:
            audio_data.extend(data)
            print(f"  -> Чанк {i}/{len(chunks)} OK")
        else:
            print(f"[!] Чанк {i} не скачался через translate_tts. Fallback на gTTS для {len(chunks) - i + 1} оставшихся...")
            remaining = chunks[i-1:]
            fallback_data = fetch_remaining_gtts(remaining)
            if fallback_data:
                audio_data.extend(fallback_data)
                print(f"[+] gTTS fallback добавил {len(fallback_data)} байт")
            else:
                print("[!] Fallback тоже не сработал — прерываем")
                return 1
            break
        time.sleep(0.6)

    if len(audio_data) > 1000:
        with open(OUTPUT_MP3, "wb") as f:
            f.write(audio_data)
        os.chmod(OUTPUT_MP3, 0o644)
        print(f"[✓] Сохранено: {OUTPUT_MP3} ({len(audio_data)} байт)")
        return 0

    print("[!] Не удалось собрать аудио")
    return 1


if __name__ == "__main__":
    exit(main())
