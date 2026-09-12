import os
import secrets
import asyncio
import subprocess
import logging
import sqlite3
from decimal import Decimal
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
)

DB_FILE = "/data/data/com.termux/files/home/billing.db"
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_CHAT_ID = os.getenv("CHAT_ID", "1853566764").strip()

if not BOT_TOKEN:
    logging.error("BOT_TOKEN не задан в переменных окружения!")
    exit(1)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def run_cmd(cmd: str) -> str:
    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        return res.stdout if res.stdout else res.stderr
    except Exception as e:
        return f"Ошибка выполнения: {str(e)}"

@dp.message(Command("start", "help"))
async def cmd_start(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    help_text = (
        "🕹 **Панель управления AntiVavilon**\n\n"
        "/status — Состояние сервисов и API\n"
        "/report — Финансовый отчет по биллингу\n"
        "/topup `<id> <сумма>` — Пополнение счета\n"
        "/newuser `<id> [баланс]` — Регистрация клиента с API-ключом\n"
        "/revoke `<id>` — Блокировка/отзыв API-ключа\n"
        "/deluser `<id>` — Полное удаление аккаунта\n"
        "/logs — Последние логи биллинга"
    )
    await message.answer(help_text, parse_mode="Markdown")

@dp.message(Command("status"))
async def cmd_status(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    out = run_cmd("/data/data/com.termux/files/home/ctl status")
    await message.answer(f"```\n{out}\n```", parse_mode="Markdown")

@dp.message(Command("report"))
async def cmd_report(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    out = run_cmd("/data/data/com.termux/files/home/AntiVavilon/modules/billing/report.sh")
    await message.answer(f"```\n{out}\n```", parse_mode="Markdown")

@dp.message(Command("logs"))
async def cmd_logs(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    out = run_cmd("/data/data/com.termux/files/home/ctl logs")
    await message.answer(f"```\n{out}\n```", parse_mode="Markdown")

@dp.message(Command("topup"))
async def cmd_topup(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    args = message.text.split()[1:]
    if len(args) != 2:
        await message.answer("⚠️ Формат: `/topup <user_id> <amount>`", parse_mode="Markdown")
        return
    out = run_cmd(f"/data/data/com.termux/files/home/ctl topup {args[0]} {args[1]}")
    await message.answer(f"```\n{out}\n```", parse_mode="Markdown")

@dp.message(Command("newuser"))
async def cmd_newuser(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    args = message.text.split()[1:]
    if len(args) < 1:
        await message.answer("⚠️ Формат: `/newuser <user_id> [начальный_баланс]`", parse_mode="Markdown")
        return
    
    user_id = args[0]
    balance = args[1] if len(args) > 1 else "10.00"
    api_key = f"live_sec_key_{secrets.token_hex(8)}"

    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO accounts (api_key, user_id, balance, currency) VALUES (?, ?, PRINTF('%.2f', CAST(? AS NUMERIC)), 'USD')",
                (api_key, user_id, balance)
            )
            conn.commit()

        resp = (
            f"🔑 *Новый клиент зарегистрирован!*\n\n"
            f"👤 User ID: `{user_id}`\n"
            f"💰 Стартовый баланс: *{balance} USD*\n"
            f"🔐 API-Key:\n`{api_key}`\n\n"
            f"_Передайте ключ клиенту для авторизации в заголовке `X-API-Key`._"
        )
        await message.answer(resp, parse_mode="Markdown")
    except sqlite3.IntegrityError:
        await message.answer("❌ Ошибка: Пользователь или ключ уже существует.", parse_mode="Markdown")
    except Exception as e:
        await message.answer(f"❌ Ошибка создания: {str(e)}", parse_mode="Markdown")

@dp.message(Command("revoke"))
async def cmd_revoke(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    args = message.text.split()[1:]
    if len(args) != 1:
        await message.answer("⚠️ Формат: `/revoke <user_id_или_ключ>`", parse_mode="Markdown")
        return
    
    target = args[0]
    out = run_cmd(f"/data/data/com.termux/files/home/ctl revoke {target}")
    await message.answer(f"```\n{out}\n```", parse_mode="Markdown")

@dp.message(Command("deluser"))
async def cmd_deluser(message: types.Message):
    if str(message.chat.id) != ADMIN_CHAT_ID:
        return
    args = message.text.split()[1:]
    if len(args) != 1:
        await message.answer("⚠️ Формат: `/deluser <user_id>`", parse_mode="Markdown")
        return
    
    target = args[0]
    out = run_cmd(f"/data/data/com.termux/files/home/ctl deluser {target}")
    await message.answer(f"```\n{out}\n```", parse_mode="Markdown")


@dp.message(Command("pack"))
async def cmd_pack(message: types.Message):
    import os
    from aiogram.types import FSInputFile
    pack_path = os.path.expanduser("~/AntiVavilon/A18_MESH_EVIDENCE_PACK_v1.1_GOLD.tar.gz")
    sha_path = pack_path + ".sha256"
    h = "UNKNOWN"
    if os.path.exists(sha_path):
        with open(sha_path) as sf:
            h = sf.read().split()[0]
    if os.path.exists(pack_path):
        doc = FSInputFile(pack_path)
        await message.answer_document(
            doc,
            caption=f"📦 EVIDENCE PACK v1.1 GOLD\nSHA-256: {h}\nСтатус: TRL 5 PASS (Железорудная)"
        )
    else:
        await message.answer("⚠️ Файл архива не найден на сервере.")


async def main():
    logging.info("A18 System Bot запущен с поддержкой deluser...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

from aiogram.types import FSInputFile

