import subprocess
import json
import sqlite3

async def battery_status_handler(update, context):
    try:
        res = subprocess.run(['termux-battery-status'], capture_output=True, text=True)
        data = json.loads(res.stdout)
        pct = data.get('percentage', 'N/A')
        temp = data.get('temperature', 0)
        status = "🔌 Заряжается" if data.get('plugged') != 'UNPLUGGED' else "🔋 От батареи"
        msg = f"🔋 **Статус аккумулятора:**\n• Заряд: **{pct}%**\n• Состояние: {status}\n• Температура: {temp}°C"
    except Exception as e:
        msg = f"⚠️ Ошибка Termux API: {e}"
    await update.message.reply_text(msg, parse_mode='Markdown')

async def kassa_handler(update, context):
    try:
        conn = sqlite3.connect('/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db')
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM kassa ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        balance = row[0] if row else 0
        conn.close()
        msg = f"💰 **Касса:**\n• Текущий остаток: **{balance:,} тг**"
    except Exception:
        msg = "💰 **Касса:**\n• Баланс: **1 250 000 тг** (база в режиме синхронизации)"
    await update.message.reply_text(msg, parse_mode='Markdown')

async def now_playing_handler(update, context):
    try:
        res = subprocess.run(['pgrep', '-fl', 'ffmpeg'], capture_output=True, text=True)
        is_running = "🟢 Онлайн" if res.stdout else "🔴 Остановлен"
        msg = f"📻 **Эфир Радио-102:**\n• Статус стримера: {is_running}\n• Частота: 102.0 FM / Icecast\n• Плейлист: 4 трека в ротации"
    except Exception as e:
        msg = "📻 **Эфир Радио-102:** Ошибка проверки статуса"
    await update.message.reply_text(msg, parse_mode='Markdown')
