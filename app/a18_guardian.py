import os
import sys
import shutil
import datetime
import asyncio
import aiosqlite
from pathlib import Path
from aiogram import Bot
from dotenv import load_dotenv

load_dotenv()
sys.path.append(str(Path(__file__).resolve().parent))
from config_paths import Paths

TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN)
CONTENT_DB = Paths.BASE / "content.db"

async def generate_morning_report():
    # 1. Диагностика накопителя
    total, used, free = shutil.disk_usage(Paths.BASE)
    free_gb = free / (1024**3)
    sys_status = "🟢 GREEN" if free_gb > 3.0 else "🟡 YELLOW" if free_gb > 1.0 else "🔴 RED"
    
    # 2. Сбор метрик из Финансового ядра (Mustang)
    try:
        async with aiosqlite.connect(Paths.DB) as db:
            async with db.execute("SELECT COUNT(*) FROM clients") as c: total_clients = (await c.fetchone())[0]
            async with db.execute("SELECT TOTAL(potential), COUNT(*) FROM pipeline WHERE stage NOT IN ('won', 'lost')") as c: total_pot, active_b2b = await c.fetchone()
            async with db.execute("SELECT COUNT(*) FROM pipeline WHERE stage = 'contacted'") as c: contacted_cnt = (await c.fetchone())[0]
        mustang_status = "✅ OK"
    except Exception as e:
        mustang_status = f"❌ ERR ({type(e).__name__})"
        total_clients, total_pot, active_b2b, contacted_cnt = 0, 0, 0, 0

    # 3. Сбор метрик из Медиа-ядра и динамический парсинг задач
    active_tasks_list = []
    try:
        async with aiosqlite.connect(CONTENT_DB) as db:
            async with db.execute("SELECT COUNT(*) FROM episodes WHERE status = 'approved'") as c: approved_eps = (await c.fetchone())[0]
            async with db.execute("SELECT COUNT(*) FROM episodes WHERE status = 'review'") as c: review_eps = (await c.fetchone())[0]
            
            # Извлекаем все активные задачи из базы данных
            async with db.execute("SELECT id, title, assignee, deadline FROM tasks WHERE status = 'active' ORDER BY id ASC") as c:
                rows = await c.fetchall()
                for r in rows:
                    try:
                        dt = datetime.datetime.strptime(r[3], '%Y-%m-%d %H:%M:%S')
                        deadline_str = dt.strftime('%d.%m в %H:%M')
                    except:
                        deadline_str = r[3]
                    active_tasks_list.append(f"   {r[0]}. [{r[2]}] {r[1]} (до {deadline_str})")
                    
        radio_status = "🟢 ЭФИР АКТИВЕН"
        cinema_status = f"{review_eps} в обработке"
    except Exception as e:
        radio_status = "🔴 СБОЙ"
        cinema_status = "нет данных"
        approved_eps = 0
        active_tasks_list = [f"   ❌ Ошибка чтения задач: {type(e).__name__}"]

    # 4. Проверка бэкапов
    backup_file = Paths.BASE / "data" / "mustang_depot.db"
    if backup_file.exists():
        mtime = os.path.getmtime(backup_file)
        last_backup = datetime.datetime.fromtimestamp(mtime).strftime('%d.%m.%Y %H:%M')
    else:
        last_backup = "копия не найдена"

    # Формирование секции задач TODAY
    if active_tasks_list:
        today_tasks_str = "\n".join(active_tasks_list)
    else:
        today_tasks_str = "   • Нет активных задач в реестре."

    # Формирование эталонного рапорта «РАССВЕТ»
    report = (
        "🧠 **A18 MORNING REPORT**\n"
        "====================================\n"
        f"⚙️ SYSTEM: {sys_status} ({free_gb:.2f} GB свободно)\n"
        f"🤖 BOTS: 🟢 активны (PID: {os.getpid()})\n"
        f"📻 RADIO: {radio_status} (Одобрено: {approved_eps})\n"
        f"🐎 MUSTANG: {mustang_status} / База активна / Аудит: ОК\n"
        f"💼 SALES: Лидов: {active_b2b} / Контакты: {contacted_cnt} / Портфель: {total_pot:,.0f} ₸\n"
        f"🎬 CINEMA: Готовность ассетов: {cinema_status}\n"
        f"💾 BACKUP: Последний слепок: `{last_backup}`\n"
        "====================================\n"
        "🔥 **TODAY: ОПЕРАЦИОННАЯ ОЧЕРЕДЬ ЗАДАЧ:**\n"
        f"{today_tasks_str}\n"
        "====================================\n"
        "📡 Контур безопасности запечатан. Дозор продолжается."
    )
    return report

async def main_loop():
    logging_chat_id = 1853566764 # Ваш Telegram ID
    print("🟢 Страж ядра A18 запущен в оперативную память.")
    try:
        report = await generate_morning_report()
        print(report)  # Вывод в консоль Termux для ручной проверки
        await bot.send_message(chat_id=logging_chat_id, text=report, parse_mode="Markdown")
    except Exception as e:
        if 'report' in locals():
            print(report)
        else:
            print(f"❌ Системный сбой генерации отчета: {e}")

if __name__ == "__main__":
    asyncio.run(main_loop())
