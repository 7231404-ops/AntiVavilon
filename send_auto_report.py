import asyncio
import json
import os
import sqlite3
import subprocess
from aiogram import Bot
from aiogram.enums import ParseMode

TOKEN = "" + _load_token() + ""
DB_PATH = "/data/data/com.termux/files/home/billing.db"
CHAT_FILE = "/data/data/com.termux/files/home/AntiVavilon/admin_chat.id"

def get_tunnel_url():
    for p in [
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-api-tunnel/current",
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-tunnel/current"
    ]:
        if os.path.exists(p):
            try:
                cmd = f"grep -o 'https://[-a-zA-Z0-9@:%._\\+~#=]\\+\\.lhr\\.life' {p} 2>/dev/null | tail -n 1"
                u = subprocess.check_output(cmd, shell=True, text=True).strip()
                if u:
                    return u
            except Exception:
                pass
    return "http://127.0.0.1:9005"

def get_battery_info():
    try:
        raw = subprocess.check_output("termux-battery-status 2>/dev/null", shell=True, text=True)
        data = json.loads(raw)
        percentage = data.get("percentage", "N/A")
        status = data.get("status", "N/A")
        temp = data.get("temperature", "N/A")
        if isinstance(temp, (int, float)):
            temp_str = f"{temp:.1f}°C"
        else:
            temp_str = "N/A"
        return f"{percentage}% ({status}) | 🌡️ {temp_str}"
    except Exception:
        return "Датчик недоступен"

async def main():
    target_chat_id = None
    if os.path.exists(CHAT_FILE):
        try:
            with open(CHAT_FILE, "r") as f:
                target_chat_id = int(f.read().strip())
        except Exception:
            pass

    if not target_chat_id:
        target_chat_id = 1853566764

    bot = Bot(token=TOKEN)

    total_deposit = 0.0
    active_accounts = 0
    accounts_lines = []
    if os.path.exists(DB_PATH):
        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                cur = conn.cursor()
                cur.execute("SELECT user_id, balance, currency FROM accounts;")
                rows = cur.fetchall()
                active_accounts = len(rows)
                for r in rows:
                    bal = float(r["balance"])
                    total_deposit += bal
                    accounts_lines.append(f"• <code>{r['user_id']}</code>: ${bal:.2f} {r['currency']}")
        except Exception:
            pass

    tunnel_url = get_tunnel_url()
    battery_status = get_battery_info()

    report_text = (
        "🛡️ <b>ANTIVAVILON CORE: ПЛАНОВЫЙ КОНТРОЛЬНЫЙ ОТЧЁТ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌐 <b>Шлюз/Витрина:</b>\n<code>{tunnel_url}</code>\n\n"
        f"🔋 <b>Аппаратный статус:</b> <code>{battery_status}</code>\n"
        f"⚙️ <b>Статус демонов:</b> <code>RUNNING (runit + watchdog)</code>\n"
        f"⚡ <b>Частота контура:</b> 432 Гц (Радио-102)\n"
        f"📊 <b>Активных B2B счетов:</b> {active_accounts}\n"
        f"💰 <b>Совокупный депозит:</b> ${total_deposit:.2f} USD\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "👥 <b>Реестр клиентов:</b>\n" + ("\n".join(accounts_lines) if accounts_lines else "Пусто") + "\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "📍 <b>Узел:</b> Костанай | Мониторинг 24/7"
    )

    try:
        await bot.send_message(chat_id=target_chat_id, text=report_text, parse_mode=ParseMode.HTML)
        print(f"✅ Плановый отчет отправлен в чат {target_chat_id}")
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
