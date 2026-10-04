#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Патч для telegram_remote_control.py:
Прием mp3/audio документов, конвертация в 432 Гц и раскладка по эфирным папкам.
"""
from pathlib import Path

target = Path.home() / "AntiVavilon" / "scripts" / "telegram_remote_control.py"
code = target.read_text(encoding="utf-8")

hook = """
        # Обработка входящих аудиофайлов для пополнения эфира Радио-102
        if "audio" in msg or ("document" in msg and msg["document"].get("mime_type", "").startswith("audio/")):
            audio_obj = msg.get("audio") or msg.get("document")
            file_id = audio_obj["file_id"]
            file_name = audio_obj.get("file_name", f"track_{int(time.time())}.mp3")
            
            send_message(chat_id, f"📥 <i>Принят трек: {file_name}. Идет конвертация в 432 Гц...</i>")
            
            # Скачивание файла через Telegram API
            try:
                f_info = requests.get(f"{API_URL}/getFile?file_id={file_id}", timeout=20).json()
                if f_info.get("ok"):
                    file_path = f_info["result"]["file_path"]
                    download_url = f"https://api.telegram.org/file/bot{TOKEN}/{file_path}"
                    
                    tmp_in = BASE_DIR / "media" / f"raw_{file_name}"
                    # Определяем текущий временной блок
                    h = datetime.now().hour
                    block = "morning" if 6 <= h < 11 else ("day" if 11 <= h < 17 else ("evening" if 17 <= h < 21 else "night"))
                    out_track = BASE_DIR / "media" / "radio" / block / f"432hz_{file_name}"
                    
                    r_file = requests.get(download_url, timeout=120)
                    tmp_in.write_bytes(r_file.content)
                    
                    # FFmpeg: смещение питча с 440 Гц на 432 Гц (asetrate/atempo) + нормализация EBU R128
                    # 44100 * (432/440) = 43298
                    cmd_convert = [
                        "ffmpeg", "-y", "-i", str(tmp_in),
                        "-af", "asetrate=44100*432/440,aresample=44100,loudnorm=I=-14:LRA=7:tp=-1.5",
                        "-c:a", "libmp3lame", "-b:a", "256k",
                        str(out_track)
                    ]
                    subprocess.run(cmd_convert, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    tmp_in.unlink(missing_ok=True)
                    
                    send_message(chat_id, f"✅ <b>Трек успешно интегрирован в эфир!</b>\\n\\n• <b>Файл:</b> {file_name}\\n• <b>Сетка:</b> блок {block}\\n• <b>Частота:</b> 432 Гц (EBU R128)")
            except Exception as e:
                send_message(chat_id, f"❌ Ошибка обработки трека: {e}")
            continue
"""

if "Принят трек" not in code and "def handle_updates" in code:
    code = code.replace("for update in updates:", "for update in updates:\n" + hook)
    target.write_text(code, encoding="utf-8")
    print("[OK] Обработчик аудио добавлен в Telegram-пульт.")
else:
    print("[INFO] Обработчик аудио уже внедрен или точка входа отличается.")
