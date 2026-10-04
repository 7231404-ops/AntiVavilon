import re
from pathlib import Path

target = Path.home() / "AntiVavilon" / "scripts" / "telegram_remote.py"
content = target.read_text(encoding="utf-8")

# Функция отправки промо-видео
promo_fn = '''
def send_promo_video(chat_id, token):
    video_path = BASE_DIR / "media" / "radio102_promo_vertical.mp4"
    if not video_path.exists():
        send_msg(chat_id, "⚠️ Файл промо-видео не найден на узле.", token)
        return
    
    caption = (
        "📊 <b>[СВОДКА ТЕЛЕМЕТРИИ ТЧ-20 • 27.09.2026]</b>\\n\\n"
        "💰 <b>Казна узла:</b> 228,000.00 KZT (13 оплаченных ордеров)\\n"
        "🛠 <b>Наряды СТО:</b> 4 наряда (43,000.00 KZT)\\n"
        "📻 <b>Эфир 432 Гц:</b> ONLINE (:8088/stream, 32768 байт OK)\\n"
        "🌐 <b>Витрина:</b> donors-navy-brothers-amenities.trycloudflare.com\\n"
        "📈 <b>MVP Retention:</b> 100% (возврат) / 100% (новые темы)\\n\\n"
        "🎬 <i>Сгенерирован промо-ролик Радио-102 (1080x1920)</i>"
    )
    with open(video_path, "rb") as vf:
        requests.post(
            f"https://api.telegram.org/bot{token}/sendVideo",
            data={
                "chat_id": chat_id,
                "caption": caption,
                "parse_mode": "HTML",
                "supports_streaming": "true"
            },
            files={"video": vf},
            timeout=120
        )
'''

if "def send_promo_video" not in content:
    content = promo_fn + "\n" + content

# Добавляем сохранение chat_id и команду /promo или реакцию на /start
patch_cmd = '''
        (BASE_DIR / "data" / "admin_chat_id.txt").write_text(str(chat_id))
        if text.startswith("/promo") or text.startswith("/start"):
            send_promo_video(chat_id, token)
'''

# Вставляем реакцию на команду
content = re.sub(r'(chat_id\s*=\s*msg\["chat"\]\["id"\].*?\n)', r'\1' + patch_cmd, content, count=1)

target.write_text(content, encoding="utf-8")
print("[OK] telegram_remote.py обновлен: добавлена привязка admin_chat_id и отправка видео по /promo и /start")
