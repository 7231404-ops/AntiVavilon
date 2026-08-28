#!/usr/bin/env python3
import json
import os
from collections import Counter, defaultdict
from datetime import datetime

# Путь к файлу логов
LOG_FILE = "feedback_log.json"

# Категории тем (ключевые слова)
TOPICS = {
    "техника": ["технически", "робот", "железо", "механизм", "двигатель", "электрика"],
    "AI": ["ии", "искусственный интеллект", "нейросеть", "ml", "машинное обучение"],
    "выпуски": ["выпуск", "эпизод", "шоу", "передача", "подкаст"],
    "гараж": ["гараж", "мастерская", "инструмент"],
    "юмор": ["смешной", "прикол", "юмор", "шутка"],
    "музыка": ["музыка", "песня", "звук", "аудио"],
}

def load_feedback():
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    data = []
    for line in lines:
        try:
            data.append(json.loads(line.strip()))
        except:
            continue
    return data

def analyze_feedback(feedback_list):
    total = len(feedback_list)
    if total == 0:
        return {"total": 0, "topics": {}, "recent": []}

    # Сбор всех текстов
    all_texts = [item["text"] for item in feedback_list]
    all_combined = " ".join(all_texts).lower()

    # Подсчёт упоминаний тем
    topic_counts = defaultdict(int)
    for topic, keywords in TOPICS.items():
        for kw in keywords:
            if kw in all_combined:
                topic_counts[topic] += 1

    # Последние 3 отзыва
    recent = feedback_list[-3:]

    return {
        "total": total,
        "topics": dict(topic_counts),
        "recent": recent,
        "last_update": datetime.now().isoformat()
    }

def format_report(stats):
    lines = []
    lines.append("📊 ДАЙДЖЕСТ ОБРАТНОЙ СВЯЗИ")
    lines.append("=" * 40)
    lines.append(f"Всего отзывов: {stats['total']}")
    lines.append(f"Последнее обновление: {stats['last_update']}")
    
    if stats['topics']:
        lines.append("\n🔥 Популярные темы:")
        for topic, count in sorted(stats['topics'].items(), key=lambda x: -x[1]):
            lines.append(f"  • {topic}: {count} упоминаний")
    else:
        lines.append("\n⚠️ Темы не обнаружены (возможно, нужно расширить словарь).")
    
    if stats['recent']:
        lines.append("\n📝 Последние отзывы:")
        for i, item in enumerate(reversed(stats['recent']), 1):
            lines.append(f"{i}. {item['text'][:80]}...")
    else:
        lines.append("\n📭 Нет отзывов.")
    
    return "\n".join(lines)

def send_telegram(text, token=None, chat_id=None):
    token = token or os.getenv("TELEGRAM_TOKEN")
    chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("❌ Не указаны TELEGRAM_TOKEN или TELEGRAM_CHAT_ID")
        return
    try:
        from telegram import Bot
        bot = Bot(token=token)
        bot.send_message(chat_id=chat_id, text=text)
        print("✅ Дайджест отправлен в Telegram")
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")

if __name__ == "__main__":
    data = load_feedback()
    stats = analyze_feedback(data)
    report = format_report(stats)
    print(report)

    # Отправка в Telegram, если заданы переменные
    if os.getenv("TELEGRAM_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"):
        send_telegram(report)
