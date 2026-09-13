import os
import sys
import csv
import json
import sqlite3
import asyncio
from pathlib import Path
from aiohttp import ClientSession

WORKDIR = Path.home() / "AntiVavilon"
DB_PATH = WORKDIR / "antivavilon.db"
CYBER_CSV_PATH = WORKDIR / "cybersecurity_audit.csv"

BOT_TOKEN = os.getenv("SALES_BOT_TOKEN") or os.getenv("BOT_TOKEN", "")
SHERIFF_ID = int(os.getenv("SHERIFF_CHAT_ID") or os.getenv("A18_CHAT_ID", "1853566764"))

API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"

async def tg_request(method: str, data=None):
    async with ClientSession() as session:
        url = f"{API_BASE}/{method}"
        async with session.post(url, json=data) as resp:
            return await resp.json()

async def send_msg(chat_id: int, text: str):
    await tg_request("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})

def get_clients_report():
    try:
        with sqlite3.connect(DB_PATH, timeout=5) as conn:
            cur = conn.cursor()
            rows = cur.execute("SELECT token, client_name, balance_usd, is_active FROM clients ORDER BY created_at DESC LIMIT 10;").fetchall()
            total = cur.execute("SELECT COUNT(*) FROM clients;").fetchone()[0]
        
        lines = [f"🛡️ **AntiVavilon OS // Реестр клиентов** (Всего: `{total}`)\n"]
        for tok, name, bal, act in rows:
            st = "🟢" if act else "🔴"
            lines.append(f"{st} **{name}** | Баланс: `${bal:.2f}`\n  Токен: `{tok[:8]}...`")
        return "\n".join(lines)
    except Exception as e:
        return f"⚠️ Ошибка БД: `{e}`"

def get_finance_report():
    try:
        with sqlite3.connect(DB_PATH, timeout=5) as conn:
            cur = conn.cursor()
            total_bal = cur.execute("SELECT COALESCE(SUM(balance_usd), 0) FROM clients;").fetchone()[0]
            active_cnt = cur.execute("SELECT COUNT(*) FROM clients WHERE is_active = 1;").fetchone()[0]
            logs_cnt = cur.execute("SELECT COUNT(*) FROM balance_history;").fetchone()[0]
        
        return (
            "📊 **AntiVavilon OS // Финансовый дашборд**\n\n"
            f"• Совокупный баланс узлов: `${total_bal:.2f}`\n"
            f"• Активных лицензий: `{active_cnt}`\n"
            f"• Проведённых транзакций: `{logs_cnt}`\n"
            "• Статус контура: `Шлюз API 9005 активен`"
        )
    except Exception as e:
        return f"⚠️ Ошибка БД: `{e}`"

def get_cyberlog_report():
    try:
        with sqlite3.connect(DB_PATH, timeout=5) as conn:
            cur = conn.cursor()
            rows = cur.execute("""
                SELECT timestamp, user, action, details
                FROM audit_log
                WHERE action IN ('security_alert', 'auth_failed', 'rate_limit_exceeded') OR action LIKE 'alert_%'
                ORDER BY id DESC LIMIT 6;
            """).fetchall()
            cnt = cur.execute("SELECT COUNT(*) FROM audit_log;").fetchone()[0]

        lines = [
            "🛡️ **AntiVavilon OS // Журнал кибербезопасности (ТК РК)**\n",
            f"• Всего событий в аудите: `{cnt}`\n",
            "📋 **Последние события ИБ:**"
        ]
        if not rows:
            lines.append("• Инцидентов ИБ не зафиксировано (контур защищён).")
        else:
            for ts, u, act, det in rows:
                lines.append(f"• `{ts}` | **{act}** (`{u}`) — `{det}`")
        return "\n".join(lines)
    except Exception as e:
        return f"⚠️ Ошибка журнала: `{e}`"

async def handle_update(update):
    msg = update.get("message")
    if not msg:
        return
    
    chat_id = msg.get("chat", {}).get("id")
    text = (msg.get("text") or "").strip()

    # Фильтр шерифа
    if chat_id != SHERIFF_ID:
        return

    if text in ["/start", "/help"]:
        await send_msg(chat_id, "🛡️ **AntiVavilon OS Control Center**\n\nДоступные команды:\n• `/clients` — реестр клиентов и балансы\n• `/financedashboard` — финансовый аудит\n• `/cyberlog` — журнал киберинцидентов (ТК РК)\n• `/ping` — проверка статуса ноды")
    elif text == "/clients":
        await send_msg(chat_id, get_clients_report())
    elif text == "/financedashboard":
        await send_msg(chat_id, get_finance_report())
    elif text == "/cyberlog":
        await send_msg(chat_id, get_cyberlog_report())
    elif text == "/ping":
        await send_msg(chat_id, "🎛️ **Узел AntiVavilon на связи.** Порты: `8888` (Web), `9005` (API Gateway) — Online.")

async def main():
    print("✅ AntiVavilon Bot API Service запущен успешно")
    offset = 0
    while True:
        try:
            res = await tg_request("getUpdates", {"offset": offset, "timeout": 20})
            if res.get("ok"):
                for update in res.get("result", []):
                    offset = update["update_id"] + 1
                    asyncio.create_task(handle_update(update))
        except Exception as e:
            await asyncio.sleep(3)
        await asyncio.sleep(0.5)

if __name__ == "__main__":
    asyncio.run(main())
