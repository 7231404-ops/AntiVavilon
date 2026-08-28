import json, os
from datetime import datetime

LOG_FILE = "feedback_log.json"

def analyze_text(text):
    return {"questions": ["Что главное?", "Какие риски?"], "report": "Анализ завершен."}

def save_feedback(text, analysis):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        json.dump({"text": text, "analysis": analysis, "timestamp": datetime.now().isoformat()}, f)
        f.write("\n")

def get_stats():
    if not os.path.exists(LOG_FILE): return {"total": 0, "recent": []}
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        data = [json.loads(line) for line in f if line.strip()]
    return {"total": len(data), "recent": [d["text"] for d in data[-3:]]}

async def handle_feedback(update, context):
    text = update.message.text.replace('/feedback', '').strip()
    if not text:
        await update.message.reply_text("Напишите отзыв: /feedback Хочу больше про роботов!")
        return
    save_feedback(text, analyze_text(text))
    await update.message.reply_text("Спасибо! Отзыв проанализирован.")

async def handle_status(update, context):
    stats = get_stats()
    await update.message.reply_text(f"📊 Отзывов: {stats['total']}\nПоследние: {', '.join(stats['recent'])}")

async def handle_report(update, context):
    await update.message.reply_text("⏳ Формирую дайджест...")

def generate_digest():
    import os, json
    LOG_FILE = "feedback_log.json"
    if not os.path.exists(LOG_FILE):
        return "📭 Отзывов пока нет."
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        data = [json.loads(line) for line in f if line.strip()]
    if not data:
        return "📭 Отзывов пока нет."
    total = len(data)
    recent = data[-5:][::-1]
    # Простая статистика по ключевым словам
    topics = {}
    for item in data:
        text = item['text'].lower()
        if 'робот' in text or 'техническ' in text or 'железо' in text:
            topics['Техника'] = topics.get('Техника', 0) + 1
        if 'ии' in text or 'искусственный интеллект' in text or 'нейросеть' in text:
            topics['AI'] = topics.get('AI', 0) + 1
        if 'выпуск' in text or 'эпизод' in text or 'шоу' in text:
            topics['Выпуски'] = topics.get('Выпуски', 0) + 1
        if 'юмор' in text or 'смеш' in text or 'прикол' in text:
            topics['Юмор'] = topics.get('Юмор', 0) + 1
    lines = ["📊 ДАЙДЖЕСТ ОБРАТНОЙ СВЯЗИ", "=" * 40, f"Всего отзывов: {total}"]
    if topics:
        lines.append("\n🔥 Популярные темы:")
        for topic, count in sorted(topics.items(), key=lambda x: -x[1]):
            lines.append(f"  • {topic}: {count} упоминаний")
    lines.append("\n📝 Последние отзывы:")
    for i, item in enumerate(recent, 1):
        lines.append(f"{i}. {item['text'][:80]}...")
    return "\n".join(lines)

# Обновляем обработчик /report
async def handle_report(update, context):
    digest = generate_digest()
    await update.message.reply_text(digest)
