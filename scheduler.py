import json, os, time, datetime

LEDGER_PATH = os.path.expanduser("~/AntiVavilon/ledger_20261104.json")
LOG_PATH = os.path.expanduser("~/AntiVavilon/telemetry_log.txt")

def send_report(report_type):
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    deals, turnover, margin = 0, 0.0, 0.0
    if os.path.exists(LEDGER_PATH):
        try:
            with open(LEDGER_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                s = data.get("summary", {})
                deals = s.get("deals_count", 0)
                turnover = s.get("turnover_kzt", 0.0)
                margin = s.get("margin_kzt", 0.0)
        except Exception:
            pass

    msg = (
        f"\n========================================\n"
        f"📊 A18 ТЕЛЕМЕТРИЯ ({report_type}/3) — {now_str}\n"
        f"• Узел: Kostanay Termux [ONLINE]\n"
        f"• Шлюз: https://a854d78371c493.lhr.life\n"
        f"• Сделок в книге: {deals}\n"
        f"• Оборот дня: {turnover:,.2f} ₸\n"
        f"• Маржа (5%): {margin:,.2f} ₸\n"
        f"• Статус: Номинальный, контур держит эфир\n"
        f"========================================\n"
    )
    with open(LOG_PATH, "a", encoding="utf-8") as lf:
        lf.write(msg)
    print(msg)

sent_14 = False
sent_23 = False

while True:
    now = datetime.datetime.now()
    if now.hour == 14 and now.minute == 0 and not sent_14:
        send_report("2")
        sent_14 = True
    if now.hour == 23 and now.minute == 59 and not sent_23:
        send_report("3")
        sent_23 = True
    time.sleep(30)
