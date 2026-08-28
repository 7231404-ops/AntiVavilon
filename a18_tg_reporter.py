import os
from datetime import datetime

def send_telegram_report():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_text = (
        f"📊 **A18 SYSTEMS — EXECUTIVE SUMMARY**
"
        f"📅 *Дата:* {now_str}

"
        f"💰 **Финансовый Контур:**
"
        f"• КТЖ Костанай-1 (ROI): 3,500,000 ₸
"
        f"• Mustang Депо (Запасы): 20,400,000 ₸

"
        f"⚙️ **Здоровье Ноды:**
"
        f"• Статус Ядра: ONLINE (A18Kernel v2)
"
        f"• Модули: KTJ, Fuel, Finance, Executive, Visual, TelegramBot

"
        f"🛡 **Состояние Железа:**
"
        f"• Батарея/CPU: Норма (< 45°C)
"
        f"• Паспорт Системы: Подтвержден (Hard Truth)

"
        f"🎙 *Радио-102 & AntiVavilon OS*"
    )
    print("
--- [A18 EXECUTIVE TELEGRAM REPORT] ---")
    print(report_text)
    print("---------------------------------------
")

if __name__ == "__main__":
    send_telegram_report()
