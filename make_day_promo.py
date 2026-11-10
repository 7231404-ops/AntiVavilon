import os, sys

WIDTH = 1080
HEIGHT = 1920
DURATION = 10
FINAL_PROMO = "radio102_day_promo.mp4"
CONFIG_PATH = os.path.expanduser("~/AntiVavilon/.tg_config")

print("[*] 1/2. Аппаратный рендеринг осциллографа Лиссажу (432 Гц)...")

# Генерируем стерео-сигнал: L=432 Гц, R=432 Гц со сдвигом фазы (чистая петля Лиссажу)
# avectorscope строит фигуру Лиссажу напрямую по координатам X/Y аудиоканалов
cmd = (
    f"ffmpeg -y "
    f"-f lavfi -i \"sine=frequency=432:duration={DURATION}\" "
    f"-f lavfi -i \"sine=frequency=216:duration={DURATION}\" "
    f"-filter_complex \""
    f"[0:a][1:a]join=inputs=2:channel_layout=stereo[stereo];"
    f"[stereo]asplit=2[a_vis][a_out];"
    f"[a_vis]avectorscope=s={WIDTH}x{HEIGHT}:m=lissajous:scale=lin:rc=0:gc=255:bc=136:rf=0:gf=80:bf=40:zoom=1.5[scope];"
    f"color=c=0x050a08:s={WIDTH}x{HEIGHT}:d={DURATION}[bg];"
    f"[bg][scope]overlay=format=auto[vout]\" "
    f"-map \"[vout]\" -map \"[a_out]\" "
    f"-c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k {FINAL_PROMO}"
)

res = os.system(cmd)
if res == 0 and os.path.exists(FINAL_PROMO):
    print(f"\n[OK] Промо-ролик успешно создан: {FINAL_PROMO} ({os.path.getsize(FINAL_PROMO)} байт)")
else:
    print("\n[!] Ошибка выполнения FFmpeg.")
    sys.exit(1)

# Выгрузка в Telegram
def get_tg():
    t, c = None, None
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            for l in f:
                if l.startswith("TG_BOT_TOKEN="): t = l.strip().split("=", 1)[1].strip('"\'')
                elif l.startswith("TG_CHAT_ID="): c = l.strip().split("=", 1)[1].strip('"\'')
    return t, c

bot_token, chat_id = get_tg()
if bot_token and chat_id and "ВАШ_" not in bot_token:
    print(f"[*] 2/2. Отправка видео и сводки в Telegram ({chat_id})...")
    caption = (
        "☀️ *ДНЕВНОЙ ЭФИР: РАДИО-102 (КОСТАНАЙ)*\n\n"
        "• Срез телеметрии: `14:00 (2/3)`\n"
        "• Фигура Лиссажу: строй Верди `432 Гц`\n"
        "• Вектор синтеза: `0 + 0 = 1`\n"
        "• Шлюз вещания: `ONLINE (200 OK)`\n\n"
        "📻 *Прямой эфир:* https://a854d78371c493.lhr.life"
    )
    cmd_tg = (
        f"curl -s -X POST https://api.telegram.org/bot{bot_token}/sendVideo "
        f"-F chat_id=\"{chat_id}\" "
        f"-F video=@\"{FINAL_PROMO}\" "
        f"-F caption=\"{caption}\" "
        f"-F parse_mode=\"Markdown\" "
        f"-F supports_streaming=\"true\""
    )
    resp = os.popen(cmd_tg).read()
    if '"ok":true' in resp:
        print("[OK] Дневная сводка и промо-ролик успешно доставлены в Telegram!")
    else:
        print(f"[!] Ответ Telegram API: {resp}")
else:
    print("[!] Токен или Chat ID не заданы в ~/.tg_config. Видео сохранено локально.")
