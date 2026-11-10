#!/usr/bin/env python3
import re, json, time, socket
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

USER_AGENT = "Mozilla/5.0 (Android; Mobile)"
CACHE_FILE = Path.home() / "AntiVavilon" / "data" / "news_cache.json"

RSS_SOURCES = [
    "https://kstnews.kz/rss",
    "https://kstnews.kz/feed",
    "https://topnews.kz/rss/",
    "https://topnews.kz/feed/",
    "https://ng.kz/rss/",
    "https://kostanay.kz/rss",
    "https://alau.kz/rss",
    "https://mk-kz.kz/rss/",
]

KNOWN_ABBR = {
    "США", "СССР", "РК", "РФ", "ТОО", "АО", "ИП", "КГБ", "МВД", "ДТП",
    "ЖКХ", "ОСАГО", "СНГ", "ЕС", "ООН", "ВОЗ", "НАТО", "МЧС", "ФСБ",
    "ЦРУ", "ВВП", "ВВС", "ТРЦ", "ТЦ", "АЗС", "АЗК", "ЖД", "НПО", "ВУЗ", "ССУЗ",
}


def network_ok(timeout=3):
    """Быстрая проверка DNS+сети через Google DNS."""
    try:
        socket.setdefaulttimeout(timeout)
        socket.gethostbyname("kstnews.kz")
        return True
    except Exception:
        return False


def clean_title(text):
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'&[a-z]+;', '', text)
    text = text.replace('"', '').replace('«', '').replace('»', '')
    text = re.sub(r'\s+', ' ', text).strip()

    words = text.split()
    multi = [w for w in words if len(re.sub(r'[^\w]', '', w)) > 2 and any(c.isalpha() for c in w)]
    if multi:
        caps_ratio = sum(1 for w in multi if w.isupper()) / len(multi)
        if caps_ratio >= 0.5:
            new_words = []
            for i, w in enumerate(words):
                clean = re.sub(r'[^\w]', '', w)
                if clean.upper() in KNOWN_ABBR:
                    new_words.append(w)
                    continue
                has_vowel = any(c in 'аеёиоуыэюяaeiouy' for c in clean.lower())
                if 2 <= len(clean) <= 5 and not has_vowel:
                    new_words.append(w)
                    continue
                if any(c.isascii() and c.isalpha() for c in clean):
                    new_words.append(w[0].upper() + w[1:].lower() if len(w) > 1 else w.upper())
                    continue
                if i == 0:
                    new_words.append(w[0].upper() + w[1:].lower() if len(w) > 1 else w.upper())
                else:
                    new_words.append(w.lower())
            text = " ".join(new_words)

    text = text.replace(":", " —")
    text = re.sub(r'\.{2,}', '.', text)       # 4+ точек → 1
    text = re.sub(r'\.\s*\.', '.', text)     # ". ." → "."
    text = re.sub(r'\.{2,}', '…', text)   # многоточия → символ …
    text = re.sub(r'…+', '…', text)         # склеиваем повторные
    text = text.replace('…', '.')           # но gTTS лучше читает точки
    text = re.sub(r'\s+', ' ', text).strip()

    if len(text) > 80:
        text = text[:77].rsplit(' ', 1)[0]
        text = text.rstrip('.,;:!?—')
        text += '...'

    return text.strip()


def fetch_rss(url, timeout=10, retries=2):
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as e:
            if attempt < retries:
                time.sleep(1.5)
            else:
                print(f"[!] {url} (попытка {attempt}): {e}")
    return None


def parse_titles(xml_bytes, limit=3):
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return []
    titles = []
    for item in root.iter("item"):
        t = item.findtext("title", "").strip()
        if t:
            titles.append(clean_title(t))
        if len(titles) >= limit:
            break
    if not titles:
        for entry in root.iter("{http://www.w3.org/2005/Atom}entry"):
            t = entry.findtext("title", "").strip()
            if t:
                titles.append(clean_title(t))
            if len(titles) >= limit:
                break
    return titles


def save_cache(titles):
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        CACHE_FILE.write_text(json.dumps({
            "titles": titles,
            "time": datetime.now().isoformat()
        }, ensure_ascii=False), encoding="utf-8")
    except Exception as e:
        print(f"[!] Cache save: {e}")


def load_cache(max_age_hours=6):
    if not CACHE_FILE.exists():
        return []
    try:
        data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        age = datetime.now() - datetime.fromisoformat(data["time"])
        if age.total_seconds() < max_age_hours * 3600:
            print(f"[*] Кэш от {data['time'][:16]} ({len(data['titles'])} заголовков)")
            return data["titles"]
    except Exception:
        pass
    return []


def get_news(limit=3):
    if not network_ok():
        print("[!] DNS не отвечает — беру кэш (если есть)")
        cached = load_cache()
        return cached[:limit]

    for url in RSS_SOURCES:
        print(f"[*] Пробую: {url}")
        data = fetch_rss(url)
        if not data:
            continue
        titles = parse_titles(data, limit=limit)
        if titles:
            print(f"[✓] Источник: {url} ({len(titles)} заголовков)")
            save_cache(titles)
            return titles

    print("[!] Все RSS недоступны — беру кэш")
    cached = load_cache(max_age_hours=24)
    return cached[:limit]


def get_news_phrase():
    titles = get_news(limit=3)
    if not titles:
        return ""
    return "Главные новости Костная. " + ". ".join(titles) + "."


if __name__ == "__main__":
    print(f"=== Тест: {datetime.now().strftime('%Y-%m-%d %H:%M')} ===")
    titles = get_news(limit=3)
    if titles:
        print("\n--- Заголовки ---")
        for i, t in enumerate(titles, 1):
            print(f"{i}. {t}")
        print("\n--- Фраза для эфира ---")
        print("Главные новости Костная. " + ". ".join(titles) + ".")
    else:
        print("\n[!] Новости недоступны — блок без заголовков")
