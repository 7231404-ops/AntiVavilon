from a18_os.core import connect
from datetime import datetime, timedelta
import os
import asyncio
from telegram import Bot

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "YOUR_TOKEN_HERE")
CHAT_ID = os.getenv("NOTIFICATION_CHAT_ID")  # задай позже

def get_upcoming(day_offset=1):
    """Возвращает сделки, у которых дедлайн наступит через day_offset дней"""
    target_date = (datetime.now() + timedelta(days=day_offset)).date().isoformat()
    with connect() as conn:
        rows = conn.execute("""
            SELECT client, product, next_step, next_step_deadline
            FROM pipeline
            WHERE next_step_deadline IS NOT NULL
              AND DATE(next_step_deadline) = DATE(?)
              AND stage != 'completed'
        """, (target_date,)).fetchall()
    return rows

def check_deadlines():
    """Проверяет дедлайны на сегодня и завтра и возвращает текст для уведомления"""
    today = datetime.now().date().isoformat()
    tomorrow = (datetime.now() + timedelta(days=1)).date().isoformat()
    
    with connect() as conn:
        # Сегодняшние дедлайны
        today_rows = conn.execute("""
            SELECT client, product, next_step, next_step_deadline
            FROM pipeline
            WHERE next_step_deadline IS NOT NULL
              AND DATE(next_step_deadline) = DATE(?)
              AND stage != 'completed'
        """, (today,)).fetchall()
        
        # Завтрашние дедлайны
        tomorrow_rows = conn.execute("""
            SELECT client, product, next_step, next_step_deadline
            FROM pipeline
            WHERE next_step_deadline IS NOT NULL
              AND DATE(next_step_deadline) = DATE(?)
              AND stage != 'completed'
        """, (tomorrow,)).fetchall()
    
    lines = []
    if today_rows:
        lines.append("⚠️ СЕГОДНЯ ИСТЕКАЕТ СРОК:")
        for client, product, step, deadline in today_rows:
            lines.append(f"  • {client}: {step} (до {deadline})")
    if tomorrow_rows:
        lines.append("📅 ЗАВТРА ИСТЕКАЕТ СРОК:")
        for client, product, step, deadline in tomorrow_rows:
            lines.append(f"  • {client}: {step} (до {deadline})")
    
    return "\n".join(lines) if lines else "✅ Ближайших дедлайнов нет."

async def send_notification(text):
    """Отправляет уведомление в Telegram"""
    if not CHAT_ID:
        print("❌ Не задан CHAT_ID для уведомлений")
        return
    bot = Bot(token=TELEGRAM_TOKEN)
    await bot.send_message(chat_id=CHAT_ID, text=text)

def run_deadline_check():
    """Функция для запуска из планировщика"""
    report = check_deadlines()
    if "⚠️" in report or "📅" in report:
        asyncio.run(send_notification(report))
    else:
        print("Нет активных дедлайнов.")
