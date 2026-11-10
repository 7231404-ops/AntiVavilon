import urllib.request
import urllib.parse
import html
import sys
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")
sys.path.insert(0, str(BASE / "scripts"))

from daily_reporter import get_tg_credentials, collect_metrics

token, chat_id = get_tg_credentials()
token = token.strip()
chat_id = str(chat_id).strip()

m = collect_metrics()
ts = m.get("timestamp", "")
paid = m.get("paid", 0)
new = m.get("new", 0)
total = m.get("total", 0)
paid_list = str(m.get("paid_list", "0"))
mem = str(m.get("mem", ""))

svc_items = []
for k, v in m.get("services", {}).items():
    svc_items.append(f"  • <code>{html.escape(str(k))}</code>: <b>{html.escape(str(v))}</b>")
svc_html = "\n".join(svc_items)

report_text = (
    "📊 <b>ОПЕРАЦИОННЫЙ ОТЧЕТ СИСТЕМЫ</b>\n"
    f"🕒 <code>{ts}</code>\n\n"
    "💰 <b>Монетизация и Заказы:</b>\n"
    f"  • Оплачено (PAID): <b>{paid}</b>\n"
    f"  • Новые (NEW): <b>{new}</b>\n"
    f"  • Всего в базе: <b>{total}</b>\n"
    f"  • Посл. оплаты: <code>{html.escape(paid_list)}</code>\n\n"
    f"⚙️ <b>Статус Сервисов:</b>\n{svc_html}\n\n"
    f"🧠 <b>Память:</b> <code>{html.escape(mem)}</code>\n"
    "🌐 <b>Вход:</b> https://webapp.a18.systems"
)

url = f"https://api.telegram.org/bot{token}/sendMessage"
payload = urllib.parse.urlencode({
    "chat_id": chat_id,
    "text": report_text,
    "parse_mode": "HTML"
}).encode("utf-8")

req = urllib.request.Request(url, data=payload, method="POST")
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        print("[✓] Отчет успешно отправлен в Telegram!")
        print(r.read().decode())
except urllib.error.HTTPError as e:
    print(f"[!] Ошибка HTTP {e.code}: {e.read().decode()}")
except Exception as e:
    print(f"[!] Исключение: {e}")
