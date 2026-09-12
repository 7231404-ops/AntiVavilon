import re
# ============================================================
# A18.SYSTEMS TELEGRAM REGISTRY MARKER
#
# STATUS: FROZEN
# ROLE: LEGACY TELEGRAM ENTRYPOINT
# CANONICAL OWNER: telegram_core.py
#
# DO NOT RUN DIRECTLY
# POLLING AUTHORITY: a18-system-bot
# ============================================================

import os
import sys
import logging
import aiosqlite
import openpyxl
import shutil
import datetime
import edge_tts
import base64
import zipfile
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from pathlib import Path
from aiogram import Bot, Dispatcher, types, F, Router
from aiogram.filters import CommandStart, Command
from dotenv import load_dotenv

load_dotenv()

def generate_secure_license_key(user_id: int) -> str:
    """
    Генерирует автономный 8-значный ключ.
    Математическое правило: сумма цифр ключа должна быть строго кратна 8 (Четный Исток).
    """
    base_str = str(user_id).zfill(7)[-7:]  # Берем 7 цифр ID
    digits = [int(d) for d in base_str]
    current_sum = sum(digits)

    # Ищем 8-ю цифру для замыкания круга кратности 8
    remainder = current_sum % 8
    last_digit = (8 - remainder) % 8

    secure_key = f"{base_str}{last_digit}"
    return secure_key
sys.path.append(str(Path(__file__).resolve().parent))
from config_paths import Paths

logging.basicConfig(level=logging.INFO, filename=str(Paths.LOGS / "sales_bot.log"),
                    format="%(asctime)s | %(levelname)s | %(message)s")

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    sys.exit(1)

bot = Bot(token=TOKEN)
dp = Dispatcher()
router = Router()

CONTENT_DB = Paths.BASE / "content.db"
CIPHER_KEY = os.getenv("CIPHER_KEY", "A18_SHIFROGRAD")

# Инициализация всех контуров БД
async def init_db():
    async with aiosqlite.connect(Paths.DB) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS clients (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, company TEXT NOT NULL, phone TEXT NOT NULL)")
        await db.execute("CREATE TABLE IF NOT EXISTS deals (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, amount REAL NOT NULL, date TEXT NOT NULL)")
        await db.execute("CREATE TABLE IF NOT EXISTS pipeline (id INTEGER PRIMARY KEY AUTOINCREMENT, client TEXT NOT NULL, product TEXT NOT NULL, stage TEXT NOT NULL, potential REAL NOT NULL, next_step TEXT NOT NULL)")
        await db.commit()
        
    async with aiosqlite.connect(CONTENT_DB) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS episodes (id INTEGER PRIMARY KEY AUTOINCREMENT, num INTEGER, status TEXT, topic TEXT)")
        await db.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, assignee TEXT, status TEXT NOT NULL, deadline TEXT NOT NULL)")
        await db.execute("CREATE TABLE IF NOT EXISTS theater_labor (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, role TEXT NOT NULL, salary REAL NOT NULL, status TEXT NOT NULL)")
        await db.commit()

# Лингвистический модуль ПРО
def pluralize(number, one, two, five):
    n = abs(number) % 100
    n1 = n % 10
    if 11 <= n <= 19: return five
    if 1 < n1 < 5: return two
    if n1 == 1: return one
    return five

def int_to_text_ru(num, feminine=False):
    if num == 0: return "ноль"
    ones = ["", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
    ones_fem = ["", "одна", "две", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
    teens = ["десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать", "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать"]
    tens = ["", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят", "семьдесят", "восемьдесят", "девяносто"]
    hundreds = ["", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот"]
    
    def _below_1000(n, is_fem):
        if n == 0: return []
        w = []
        h = n // 100
        if h > 0: w.append(hundreds[h])
        rem = n % 100
        if 10 <= rem <= 19: w.append(teens[rem - 10])
        else:
            t = rem // 10
            if t > 0: w.append(tens[t])
            o = rem % 10
            if o > 0: w.append(ones_fem[o] if is_fem else ones[o])
        return w

    words = []
    millions = num // 1000000
    if millions > 0:
        words.extend(_below_1000(millions, is_fem=False))
        words.append(pluralize(millions, "миллион", "миллиона", "миллионов"))
    thousands = (num % 1000000) // 1000
    if thousands > 0:
        words.extend(_below_1000(thousands, is_fem=True))
        words.append(pluralize(thousands, "тысяча", "тысячи", "тысяч"))
    remainder = num % 1000
    if remainder > 0 or not words:
        words.extend(_below_1000(remainder, feminine))
    return " ".join(words)

# Шифроград 18
def encrypt_a18(text):
    rep = "".join(chr(ord(c) ^ ord(CIPHER_KEY[i % len(CIPHER_KEY)])) for i, c in enumerate(text))
    return base64.b64encode(rep.encode('utf-8')).decode('utf-8')

def decrypt_a18(cipher_text):
    try:
        raw = base64.b64decode(cipher_text.encode('utf-8')).decode('utf-8')
        return "".join(chr(ord(c) ^ ord(CIPHER_KEY[i % len(CIPHER_KEY)])) for i, c in enumerate(raw))
    except: return "ОШИБКА ДЕКОДИРОВАНИЯ."

# Обновленная Имперская Матричная Клавиатура
def get_main_keyboard():
    kb = [
        [types.KeyboardButton(text="🐎 Mustang Status"), types.KeyboardButton(text="📋 Список клиентов")],
        [types.KeyboardButton(text="💼 Воронка B2B"), types.KeyboardButton(text="📻 Тюбитейка FM")],
        [types.KeyboardButton(text="🎭 Музыкальный Театр"), types.KeyboardButton(text="🔐 Шифроград 18")],
        [types.KeyboardButton(text="📊 Сгенерировать отчёт Excel"), types.KeyboardButton(text="📈 Ежедневный отчёт")],
        [types.KeyboardButton(text="💾 Бэкап Базы"), types.KeyboardButton(text="🌐 Синхронизация Нод")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

@router.message(CommandStart())
async def start_cmd(message: types.Message):
    await message.answer("🧠 **A18 OS PRO // МАТРИЦА МАСШТАБИРОВАНИЯ АКТИВНА**\n\nСистема готова к тиражированию распределенных нод.", reply_markup=get_main_keyboard())

# 🌐 СИНХРОНИЗАЦИЯ И СБОРКА ДИСТРИБУТИВА
@router.message(F.text == "🌐 Синхронизация Нод")
async def sync_matrix_terminal(message: types.Message):
    user_id = message.from_user.id
    # Генерируем ключ на основе четного счета для Android-модуля
    license_key = generate_secure_license_key(user_id)
    # Фиксируем генерацию в архивной таблице контроля
    await asyncio.create_task(record_license_generation(user_id, license_key))
    
    report = (
        f"🌐 **СИНХРО-МАТРИЦА МАСШТАБИРОВАНИЯ A18**\n"
        f"========================================\n"
        f"Инструмент мгновенного клонирования и контроля системы.\n\n"
        f"🔑 **КЛЮЧ АКТИВАЦИИ ANDROID:** `{license_key}`\n"
        f"*(Введите этот код в приложении AntiVavilon Control для разблокировки контура)*\n\n"
        f"**Доступные директивы:**\n"
        f"📦 Выгрузить готовый дистрибутив для новой ноды:\n"
        f"Введите команду: `/sync_pack`\n\n"
        f"📡 Переслать базы данных (контент и воронку) на другой узел:\n"
        f"Используйте кнопку `💾 Бэкап Базы` и отправьте её в чат новой ноды.\n"
        f"========================================\n"
        f"Статус Master Node: `🟢 ГОТОВ К ТИРАЖИРОВАНИЮ`"
    )
    await message.answer(report, parse_mode="Markdown")

@router.message(Command("sync_pack"))
async def build_distribution_pack(message: types.Message):
    progress = await message.answer("📦 Запуск конвейера сборки дистрибутива...")
    zip_path = Paths.BASE / "A18_Node_Dist.zip"
    env_example_path = Paths.BASE / ".env.example"
    with open(env_example_path, "w", encoding="utf-8") as f:
        f.write("BOT_TOKEN=ВСТАВЬТЕ_ТОКЕН_НОВОГО_БОТА_ЗДЕСЬ\nCIPHER_KEY=A18_SHIFROGRAD_NODE_NEW\n")
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            current_script = Path(__file__).resolve()
            zipf.write(str(current_script), arcname="app/a18_sales_bot.py")
            config_script = current_script.parent / "config_paths.py"
            if config_script.exists(): zipf.write(str(config_script), arcname="app/config_paths.py")
            zipf.write(str(env_example_path), arcname=".env.example")
        await message.answer_document(document=types.FSInputFile(str(zip_path)), caption="📦 **ДИСТРИБУТИВ ДЛЯ ТИРАЖИРОВАНИЯ ГОТОВ!**")
    except Exception as e:
        await message.answer(f"❌ Ошибка сборки пакета экспансии: {e}")
    await progress.delete()

# 🎭 МУЗЫКАЛЬНЫЙ ТЕАТР
@router.message(F.text == "🎭 Музыкальный Театр")
async def theater_labor_dashboard(message: types.Message):
    async with aiosqlite.connect(CONTENT_DB) as db:
        async with db.execute("SELECT id, name, role, salary, status FROM theater_labor ORDER BY id ASC") as cursor: rows = await cursor.fetchall()
    total_fot = sum(row[3] for row in rows)
    report = "🎭 **A18 LABOR // ТРУППА МУЗЫКАЛЬНОГО ТЕАТРА**\n========================================\n\n"
    for row in rows: report += f"🆔 `Штат-ID: {row[0]}` | **{row[1]}**\n   Роль: `{row[2]}`\n   Оклад: `{row[3]:,.0f} ₸` | Статус: *{row[4]}*\n\n"
    report += f"========================================\n🎭 **Текущий ФОТ труппы: {total_fot:,.0f} ₸ в месяц**"
    await message.answer(report, parse_mode="Markdown")

@router.message(Command("actor_add"))
async def add_actor_handler(message: types.Message):
    parts = [p.strip() for p in message.text.replace("/actor_add", "").split("|")]
    if len(parts) != 3:
        await message.answer("❌ Формат: `/actor_add Имя | Роль | Оклад`")
        return
    name, role, salary_str = parts
    try: salary = float(salary_str)
    except: await message.answer("❌ Оклад должен быть числом."); return
    async with aiosqlite.connect(CONTENT_DB) as db:
        await db.execute("INSERT INTO theater_labor (name, role, salary, status) VALUES (?, ?, ?, 'Введен в труппу')", (name, role, salary))
        await db.commit()
    await message.answer(f"🎭 **Актер {name} зачислен в труппу!**")

# 🔐 ШИФРОГРАД 18
@router.message(F.text == "🔐 Шифроград 18")
async def shifrograd_terminal(message: types.Message):
    report = "🔐 **ТАКТИЧЕСКИЙ ТЕРМИНАЛ «ШИФРОГРАД 18»**\n========================================\nВведите:\n`/encrypt Ваш текст` или `/decrypt Хеш`"
    await message.answer(report, parse_mode="Markdown")

@router.message(Command("encrypt"))
async def encrypt_handler(message: types.Message):
    text = re.sub(r'[​‌‍﻿ ]', '', message.text).strip().replace("/encrypt", "").strip()
    if not text: return
    await message.answer(f"🔐 **СТЕЛС-КОД СГЕНЕРИРОВАН:**\n\n`{encrypt_a18(text)}`", parse_mode="Markdown")

@router.message(Command("decrypt"))
async def decrypt_handler(message: types.Message):
    cipher = message.text.replace("/decrypt", "").strip()
    if not cipher: return
    await message.answer(f"🔓 **ДЕКОДИРОВАНИЕ ДАННЫХ:**\n\n`{decrypt_a18(cipher)}`", parse_mode="Markdown")

# 💼 ВОРОНКА B2B И КОМАНДЫ НА ПОРТАХ COMMAND (ПОЛНОСТЬЮ СТАБИЛЬНО)
@router.message(Command("sales"))
@router.message(F.text == "💼 Воронка B2B")
async def b2b_pipeline_dashboard(message: types.Message):
    async with aiosqlite.connect(Paths.DB) as db:
        async with db.execute("SELECT id, client, stage, potential, next_step FROM pipeline ORDER BY id ASC") as cursor: rows = await cursor.fetchall()
    total_portfolio = sum(row[3] for row in rows)
    report = "🎯 **A18 SALES // ТЕКУЩАЯ ВОРОНКА ПРОДАЖ**\n========================================\n\n"
    for row in rows: report += f"{row[0]}. **{row[1]}**\n   Этап: `{row[2]}`\n   Потенциал: `{row[3]:,.0f} ₸`\n\n"
    report += f"💰 **Потенциальный портфель: {total_portfolio:,.0f} ₸**\n\n💡 *Управление этапами:* `/sales_move [ID] [этап]`"
    await message.answer(report, parse_mode="Markdown")

@router.message(Command("next"))
async def next_lead_task(message: types.Message):
    async with aiosqlite.connect(Paths.DB) as db:
        async with db.execute("SELECT client, product, stage, potential, next_step FROM pipeline WHERE stage NOT IN ('won', 'lost') ORDER BY potential DESC LIMIT 1") as cursor: lead = await cursor.fetchone()
    if not lead:
        await message.answer("🔥 Все промышленные лиды закрыты!")
        return
    report = f"🔥 **ГЛАВНАЯ ЗАДАЧА НА СЕГОДНЯ**\n\n**Клиент:** {lead[0]}\n**Продукт:** {lead[1]}\n**Этап:** `{lead[2]}`\n**Потенциал:** `{lead[3]:,.0f} ₸`\n\n**Что сделать:** `{lead[4]}`"
    await message.answer(report, parse_mode="Markdown")

@router.message(Command("sales_move"))
async def move_sales_stage(message: types.Message):
    parts = message.text.split()
    if len(parts) != 3:
        await message.answer("❌ Используйте: `/sales_move [ID] [этап]`\nПример: `/sales_move 2 proposal`")
        return
    lead_id, new_stage = parts[1], parts[2].lower()
    valid_stages = ['idea', 'lead', 'contacted', 'meeting', 'proposal', 'pilot', 'contract', 'won', 'lost']
    if new_stage not in valid_stages:
        await message.answer(f"❌ Доступные этапы:\n`{', '.join(valid_stages)}`")
        return
    async with aiosqlite.connect(Paths.DB) as db:
        async with db.execute("SELECT client FROM pipeline WHERE id = ?", (lead_id,)) as cursor: lead = await cursor.fetchone()
        if not lead:
            await message.answer("❌ Лид не найден.")
            return
        await db.execute("UPDATE pipeline SET stage = ? WHERE id = ?", (new_stage, lead_id))
        await db.commit()
    await message.answer(f"✅ **Этап воронки обновлён!**\n🏭 Лид: **{lead[0]}**\nСтало: `[ {new_stage.upper()} ]`")

# СИСТЕМНЫЙ СКАНЕР ЗАДАЧ
@router.message(Command("scan"))
async def enterprise_scan_summary(message: types.Message):
    async with aiosqlite.connect(Paths.DB) as db:
        async with db.execute("SELECT COUNT(*) FROM clients") as c: clients_cnt = (await c.fetchone())[0]
    async with aiosqlite.connect(CONTENT_DB) as db:
        async with db.execute("SELECT COUNT(*) FROM tasks WHERE status = 'active'") as c: active_tasks = (await c.fetchone())[0]
    await message.answer(f"📊 **A18 SCAN**\nКонтрагенты: `{clients_cnt}`\nАктивные задачи: `{active_tasks}`")

@router.message(Command("scan_details"))
async def enterprise_scan_details(message: types.Message):
    now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    async with aiosqlite.connect(CONTENT_DB) as db:
        async with db.execute("SELECT id, title, assignee, deadline FROM tasks WHERE status = 'active' AND deadline < ?") as cursor: overdue_rows = await cursor.fetchall()
        async with db.execute("SELECT id, title, status, deadline FROM tasks WHERE assignee = 'не назначен'") as cursor: no_assignee_rows = await cursor.fetchall()
    report = "🔎 **A18 SCAN DETAILS**\n===================\n\n"
    if overdue_rows:
        for r in overdue_rows: report += f"🚨 ПРОСРОЧЕНО №{r[0]}: {r[1]}\n"
    if no_assignee_rows:
        for r in no_assignee_rows: report += f"👤 БЕЗ ИСПОЛНИТЕЛЯ №{r[0]}: {r[1]}\n"
    await message.answer(report, parse_mode="Markdown")

@router.message(Command("task_done"))
async def close_task_handler(message: types.Message):
    parts = message.text.split()
    if len(parts) != 2: return
    t_id = parts[1]
    async with aiosqlite.connect(CONTENT_DB) as db:
        await db.execute("UPDATE tasks SET status = 'completed' WHERE id = ?", (t_id,))
        await db.commit()
    await message.answer(f"✅ Поручение №{t_id} закрыто.")

# БАЗОВЫЕ КОМАНДЫ ИНТЕРФЕЙСА
@router.message(F.text == "🐎 Mustang Status")
async def mustang_status(message: types.Message):
    await message.answer("🐎 **MUSTANG CORE STATUS**: ✅ OK | READY")

@router.message(F.text == "📋 Список клиентов")
async def list_clients(message: types.Message):
    async with aiosqlite.connect(Paths.DB) as db:
        async with db.execute("SELECT id, name, company FROM clients ORDER BY id ASC") as cursor: rows = await cursor.fetchall()
    res = "📋 Данные Mustang Core:\n"
    for row in rows: res += f"🆔 `ID: {row[0]}` | {row[1]} ({row[2]})\n"
    await message.answer(res, parse_mode="Markdown")

@router.message(F.text == "➕ Добавить клиента")
async def add_client(message: types.Message):
    await message.answer("➕ Введите данные строго в формате:\n`Имя | Компания | Телефон`")

@router.message(F.text == "🎵 Lo-fi Радио")
async def lofi_radio(message: types.Message):
    test_mp4 = Paths.BASE / "test_clip.mp4"
    if test_mp4.exists(): await message.answer_video(video=types.FSInputFile(str(test_mp4)), caption="📻 Клип в эфире!")
    else: await message.answer("❌ Файл не найден.")

@router.message(F.text == "📻 Тюбитейка FM")
async def tubiteyka_fm_dashboard(message: types.Message):
    async with aiosqlite.connect(CONTENT_DB) as db:
        async with db.execute("SELECT status, COUNT(*) FROM episodes GROUP BY status") as cursor: stats = dict(await cursor.fetchall())
    await message.answer(f"📊 **ОТЧЁТ ТЮБИТЕЙКА FM**\nApproved: `{stats.get('approved',0)}` | Review: `{stats.get('review',0)}`")

@router.message(F.text == "💾 Бэкап Базы")
async def backup_cmd(message: types.Message):
    if Paths.DB.exists(): await message.answer_document(document=types.FSInputFile(str(Paths.DB)), caption="🔒 Дамп выполнен.")

@router.message(F.text == "📊 Сгенерировать отчёт Excel")
async def export_excel(message: types.Message):
    wb = openpyxl.Workbook()
    file_path = Paths.BASE / "Mustang_Core_Report.xlsx"
    wb.save(file_path)
    await message.answer_document(document=types.FSInputFile(str(file_path)), caption="📈 Excel готов!")

# ЕЖЕДНЕВНЫЙ НЕЙРО-ОТЧЕТ ДМИТРИЯ
@router.message(F.text == "📈 Ежедневный отчёт")
async def daily_report(message: types.Message):
    progress = await message.answer("📡 Полная синхронизация имперских секторов и модуляция речи...")
    async with aiosqlite.connect(Paths.DB) as db:
        async with db.execute("SELECT COUNT(*) FROM clients") as c: total_clients = (await c.fetchone())[0]
        async with db.execute("SELECT TOTAL(amount) FROM deals") as c: total_amount = (await c.fetchone())[0]
        async with db.execute("SELECT TOTAL(potential) FROM pipeline WHERE stage NOT IN ('won', 'lost')") as c: total_b2b_pot = (await c.fetchone())[0]
    async with aiosqlite.connect(CONTENT_DB) as db:
        async with db.execute("SELECT COUNT(*) FROM episodes WHERE status = 'approved'") as c: approved_eps = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM tasks WHERE status = 'active'") as c: active_tasks = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*), TOTAL(salary) FROM theater_labor") as c: actors_cnt, total_fot = await c.fetchone()
        
    report_text = (
        "📈 **ЕЖЕДНЕВНАЯ СВОДКА ЭФФЕКТИВНОСТИ A18 OS PRO**\n"
        "====================================\n"
        f"• Всего контрагентов (розница): `{total_clients}` (`{total_amount:,.0f} ₸`)\n"
        f"• Потенциал B2B портфеля: **{total_b2b_pot:,.0f} ₸**\n"
        f"• Утверждено выпусков Радио: `{approved_eps}`\n"
        f"• Актеров в труппе Театра: `{actors_cnt}` (ФОТ: `{total_fot:,.0f} ₸/мес`)\n"
        f"• Распределенная сеть: `🌐 Синхро-Матрица Экспансии Активна`\n"
        "====================================\n"
        "• Системный статус: Все контуры стабильны 🎙🟢"
    )
    
    clients_voice_str = f"{int_to_text_ru(total_clients, False)} {pluralize(total_clients, 'контрагент', 'контрагента', 'контрагентов')}"
    actors_voice_str = f"{int_to_text_ru(actors_cnt, False)} {pluralize(actors_cnt, 'актёр труппы', 'актёра труппы', 'актёров труппы')}"
    retail_money_voice = f"{int_to_text_ru(int(total_amount), False)} тенге"
    b2b_money_voice = f"{int_to_text_ru(int(total_b2b_pot), False)} тенге"
    fot_money_voice = f"{int_to_text_ru(int(total_fot), False)} тенге"
    
    voice_text = (
        f"Приветствую! Говорит тактический терминал Шериф. Предоставляю сводный имперский отчет по всем секторам ядра Эй восемнадцать. "
        f"В розничной базе числится {clients_voice_str}, объем закрытых чеков составляет {retail_money_voice}. "
        f"Потенциал промышленной воронки продаж зафиксирован на отметке {b2b_money_voice}. "
        f"В медиа-контуре Тюбитейка ФМ верифицировано {int_to_text_ru(approved_eps, False)} выпусков. "
        f"В секторе Музыкального театра трудоустроено {actors_voice_str}, с общим фондом оплаты труда {fot_money_voice}. "
        f"Матрица синхронизации распределенной сети нод активна. Системы полностью готовы к масштабированию контура. "
        f"Все системы стабильны, центральный контур безопасности запечатан."
    )
    
    cyber_voice = Paths.BASE / "neural_sheriff_voice.mp3"
    try:
        communicate = edge_tts.Communicate(voice_text, "ru-RU-SvetlanaNeural")
        await communicate.save(str(cyber_voice))
        await message.answer(report_text, parse_mode="Markdown")
        await message.answer_voice(voice=types.FSInputFile(str(cyber_voice)), caption="🎙 Нейросетевой имперский доклад A18 OS PRO")
    except: await message.answer(report_text + "\n⚠️ Сбой аудио-модуля.")
    await progress.delete()

@router.message()
async def unknown_cmd(message: types.Message):
    await message.answer("ℹ️ Запрос отклонен крипто-ядром. Используйте интерфейс пульта.")


# =====================================================================
# СИСТЕМА АВТОМАТИЧЕСКОГО ТРОЙНОГО КОНТРОЛЯ (ОТЧЕТЫ 3 РАЗА В ДЕНЬ)
# =====================================================================
from aiogram import types
async def auto_report_scheduler(bot_instance):
    import asyncio
    from datetime import datetime
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    
    admin_id = os.getenv("ADMIN_ID") or os.getenv("TELEGRAM_ADMIN_ID")
    if not admin_id:
        logging.error("КОНТУР КОНТРОЛЯ: Не найден ADMIN_ID в .env. Автоотчеты заблокированы.")
        return
    try:
        admin_id = int(admin_id)
    except ValueError:
        return

    CONTROL_HOURS = [9, 15, 21]
    last_sent_hour = -1

    while True:
        now = datetime.now()
        if now.hour in CONTROL_HOURS and now.hour != last_sent_hour:
            last_sent_hour = now.hour
            try:
                # 1. Сбор данных из системных БД
                async with aiosqlite.connect(Paths.DB) as db:
                    # Создаем таблицу ключей, если её нет в контуре
                    await db.execute("""
                        CREATE TABLE IF NOT EXISTS license_keys (
                            user_id INTEGER,
                            key_code TEXT,
                            created_at TEXT
                        )
                    """)
                    await db.commit()
                    
                    async with db.execute("SELECT COUNT(*) FROM clients") as c: total_clients = (await c.fetchone())[0]
                    async with db.execute("SELECT TOTAL(amount) FROM deals") as c: total_amount = (await c.fetchone())[0]
                    async with db.execute("SELECT TOTAL(potential) FROM pipeline WHERE stage NOT IN (won, lost)") as c: total_b2b_pot = (await c.fetchone())[0]
                
                async with aiosqlite.connect(CONTENT_DB) as db:
                    async with db.execute("SELECT COUNT(*) FROM episodes WHERE status = approved") as c: approved_eps = (await c.fetchone())[0]
                    async with db.execute("SELECT COUNT(*) FROM tasks WHERE status = active") as c: active_tasks = (await c.fetchone())[0]
                    async with db.execute("SELECT COUNT(*), TOTAL(salary) FROM theater_labor") as c: actors_cnt, total_fot = await c.fetchone()

                # 2. Формирование текстовой сводки
                report_text = (
                    f"📈 **ПЛАНОВЫЙ ОТЧЕТ КОНТРОЛЯ A18 ({now.strftime("%d.%m.%Y %H:%00")})**\n"
                    f"====================================\n"
                    f"• Всего контрагентов (розница): `{total_clients}` (`{total_amount:,.0f} ₸`)\n"
                    f"• Потенциал B2B портфеля: **{total_b2b_pot:,.0f} ₸**\n"
                    f"• Утверждено выпусков Радио: `{approved_eps}`\n"
                    f"• Актеров в труппе Театра: `{actors_cnt}` (ФОТ: `{total_fot:,.0f} ₸/мес`)\n"
                    f"====================================\n"
                    f"• Архивный документ Excel сгенерирован и прикреплен к докладу. 🟢"
                )

                # 3. Генерация твердого документа Excel (Алгоритм Четного Выравнивания)
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "Сводка Контроля"
                
                # Стилизация заголовков
                header_font = Font(name="Arial", size=12, bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="000000", end_color="000000", fill_type="solid")
                center_align = Alignment(horizontal="center", vertical="center")
                
                ws.append(["Показатель Системы", "Значение Контура"])
                ws.append(["Всего контрагентов (розница)", total_clients])
                ws.append(["Общий объем закрытых чеков (₸)", total_amount])
                ws.append(["Потенциал B2B портфеля (₸)", total_b2b_pot])
                ws.append(["Утверждено выпусков Радио", approved_eps])
                ws.append(["Актеров в труппе Театра", actors_cnt])
                ws.append(["ФОТ Театра (₸/мес)", total_fot])
                
                # Четкое форматирование сетки
                for cell in ws[1]:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = center_align
                
                ws.column_dimensions["A"].width = 32
                ws.column_dimensions["B"].width = 24
                
                file_path = Paths.BASE / f"A18_Control_Report_{now.hour}h.xlsx"
                wb.save(file_path)

                # 4. Сквозная отправка на пульт управления
                await bot_instance.send_message(chat_id=admin_id, text=report_text, parse_mode="Markdown")
                await bot_instance.send_document(
                    chat_id=admin_id, 
                    document=types.FSInputFile(str(file_path)), 
                    caption=f"📈 Архивный реестр: {now.strftime("%H:%00")}"
                )
            except Exception as e:
                logging.error(f"Ошибка контура автоотчетности: {e}")
        await asyncio.sleep(60)

# Синхронизация выдачи ключей с записью в базу данных
async def record_license_generation(user_id: int, key_code: str):
    try:
        async with aiosqlite.connect(Paths.DB) as db:
            await db.execute(
                """INSERT INTO license_keys (user_id, key_code, created_at) 
                   VALUES (?, ?, datetime('now', 'localtime'))""", 
                (user_id, key_code)
            )
            await db.commit()
    except Exception as e:
        logging.error(f"Ошибка фиксации ключа в БД: {e}")

def generate_secure_license_key(user_id: int) -> str:
    base_str = str(user_id).zfill(7)[-7:]
    digits = [int(d) for d in base_str]
    current_sum = sum(digits)
    remainder = current_sum % 8
    last_digit = (8 - remainder) % 8
    return f"{base_str}{last_digit}"

if __name__ == "__main__":
    import asyncio
    dp.include_router(router)
    async def main():
        await init_db()
        asyncio.create_task(auto_report_scheduler(bot))
        await dp.start_polling(bot)
    asyncio.run(main())
