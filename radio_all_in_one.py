import os
import sys
import time
import math
import json
import gzip
import shutil
import subprocess
import threading
import requests
import smtplib
from email.mime.text import MIMEText

LOG_DIR = os.path.expanduser('~/AntiVavilon/logs')
LOG_FILE = os.path.join(LOG_DIR, 'node.log')
ARCHIVE_DIR = os.path.join(LOG_DIR, 'archive')
SNAP_FILE = os.path.expanduser('~/AntiVavilon/snap.jpg')
VIDEO_FILE = os.path.expanduser('~/AntiVavilon/video.mp4')

TG_TOKEN_FILE = os.path.expanduser('~/.bot_token')
TG_CHAT_FILE = os.path.expanduser('~/.channel_id')
MAIL_PASS_FILE = os.path.expanduser('~/.mail_pass')
PHONE_NUMBER = '+77785604142'
EMAIL_USER = '7231404@gmail.com'

START_TIME = time.time()
CURRENT_FREQ = "432 Hz"
GUARD_ACTIVE = False

def log_event(event: str):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] {event}\n"
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry)
    except Exception:
        pass
    print(log_entry.strip())

def get_battery_info():
    try:
        res = subprocess.run(['termux-battery-status'], capture_output=True, text=True, timeout=5)
        if res.returncode == 0:
            data = json.loads(res.stdout)
            return data.get('percentage', 0), data.get('status', 'Unknown')
    except Exception:
        pass
    return None, None

def send_telegram(text: str, custom_chat_id: str = None) -> bool:
    if os.path.exists(TG_TOKEN_FILE):
        try:
            token = open(TG_TOKEN_FILE).read().strip()
            chat_id = custom_chat_id or (open(TG_CHAT_FILE).read().strip() if os.path.exists(TG_CHAT_FILE) else None)
            if not chat_id:
                return False
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            res = requests.post(url, data={'chat_id': chat_id, 'text': text, 'parse_mode': 'HTML'}, timeout=8)
            return res.status_code == 200
        except Exception as e:
            log_event(f"TG ERROR: {e}")
            return False
    return False

def send_telegram_photo(photo_path: str, caption: str, custom_chat_id: str = None) -> bool:
    if os.path.exists(TG_TOKEN_FILE) and os.path.exists(photo_path):
        try:
            token = open(TG_TOKEN_FILE).read().strip()
            chat_id = custom_chat_id or (open(TG_CHAT_FILE).read().strip() if os.path.exists(TG_CHAT_FILE) else None)
            if not chat_id:
                return False
            url = f"https://api.telegram.org/bot{token}/sendPhoto"
            with open(photo_path, 'rb') as photo_file:
                files = {'photo': photo_file}
                data = {'chat_id': chat_id, 'caption': caption, 'parse_mode': 'HTML'}
                res = requests.post(url, files=files, data=data, timeout=20)
            return res.status_code == 200
        except Exception as e:
            log_event(f"TG PHOTO ERROR: {e}")
            return False
    return False

def send_telegram_video(video_path: str, caption: str, custom_chat_id: str = None) -> bool:
    if os.path.exists(TG_TOKEN_FILE) and os.path.exists(video_path):
        try:
            token = open(TG_TOKEN_FILE).read().strip()
            chat_id = custom_chat_id or (open(TG_CHAT_FILE).read().strip() if os.path.exists(TG_CHAT_FILE) else None)
            if not chat_id:
                return False
            url = f"https://api.telegram.org/bot{token}/sendVideo"
            with open(video_path, 'rb') as video_file:
                files = {'video': video_file}
                data = {'chat_id': chat_id, 'caption': caption, 'parse_mode': 'HTML'}
                res = requests.post(url, files=files, data=data, timeout=40)
            return res.status_code == 200
        except Exception as e:
            log_event(f"TG VIDEO ERROR: {e}")
            return False
    return False

def take_photo_and_send(camera_id: int, chat_id: str, label: str, custom_caption: str = None):
    try:
        log_event(f"Фиксация «Око»: снимок с камеры {camera_id} ({label})")
        if os.path.exists(SNAP_FILE):
            os.remove(SNAP_FILE)
        
        res = subprocess.run(['termux-camera-photo', '-c', str(camera_id), SNAP_FILE], capture_output=True, timeout=12)
        if res.returncode == 0 and os.path.exists(SNAP_FILE):
            caption = custom_caption or f"👁 <b>Око: Фиксация периметра</b>\nКамера: {label}\nВремя: {time.strftime('%H:%M:%S')}"
            send_telegram_photo(SNAP_FILE, caption, custom_chat_id=chat_id)
            log_event(f"Снимок успешно отправлен ({label})")
        else:
            if not custom_caption:
                send_telegram(f"❌ Ошибка захвата камеры {label}.", custom_chat_id=chat_id)
            log_event("Ошибка termux-camera-photo")
    except Exception as e:
        log_event(f"Сбой съемки фото: {e}")

def record_video_and_send(camera_id: int, chat_id: str, label: str, duration: int = 5):
    try:
        log_event(f"Фиксация «Око Видео»: запись {duration} сек с камеры {camera_id} ({label})")
        if os.path.exists(VIDEO_FILE):
            os.remove(VIDEO_FILE)
        
        # Запись видео через Termux API
        res = subprocess.run(['termux-camera-video', '-d', str(duration), '-c', str(camera_id), VIDEO_FILE], capture_output=True, timeout=duration + 10)
        if res.returncode == 0 and os.path.exists(VIDEO_FILE) and os.path.getsize(VIDEO_FILE) > 1000:
            caption = f"🎥 <b>Око: Видеофиксация ({duration} сек)</b>\nКамера: {label}\nВремя: {time.strftime('%H:%M:%S')}"
            send_telegram_video(VIDEO_FILE, caption, custom_chat_id=chat_id)
            log_event(f"Видео успешно отправлено ({label})")
        else:
            send_telegram(f"❌ Ошибка записи видео с камеры {label}.", custom_chat_id=chat_id)
            log_event("Ошибка termux-camera-video")
    except Exception as e:
        log_event(f"Сбой записи видео: {e}")
        send_telegram(f"❌ Сбой видео: {e}", custom_chat_id=chat_id)

def send_email(subject: str, text: str) -> bool:
    if os.path.exists(MAIL_PASS_FILE):
        try:
            mail_pass = open(MAIL_PASS_FILE, 'r', encoding='ascii').read().strip()
            msg = MIMEText(text, 'html', 'utf-8')
            msg['Subject'] = f"[AntiVavilon] {subject}"
            msg['From'] = f"AntiVavilon Node <{EMAIL_USER}>"
            msg['To'] = EMAIL_USER
            with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=10) as server:
                server.login(EMAIL_USER, mail_pass)
                server.sendmail(EMAIL_USER, [EMAIL_USER], msg.as_bytes())
            return True
        except Exception as e:
            log_event(f"MAIL ERROR: {e}")
            return False
    return False

def send_sms(text: str) -> bool:
    try:
        res = subprocess.run(['termux-sms-send', '-n', PHONE_NUMBER, f"[AntiVavilon] {text}"], capture_output=True, timeout=5)
        return res.returncode == 0
    except Exception as e:
        log_event(f"SMS ERROR: {e}")
        return False

def trigger_alert(reason: str, critical: bool = False):
    log_event(f"ALERT TRIGGERED: {reason} (Critical={critical})")
    send_telegram(f"🚨 <b>ТРЕВОГА УЗЛА</b>\n{reason}")
    send_email("ТРЕВОГА УЗЛА", f"<h3 style='color:red;'>Внимание!</h3><p>{reason}</p>")
    if critical:
        send_sms(f"КРИТ: {reason}")

def rotate_logs():
    yesterday = time.strftime('%Y-%m-%d', time.localtime(time.time() - 86400))
    archive_path = os.path.join(ARCHIVE_DIR, f"{yesterday}.log.gz")
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, 'rb') as f_in:
                with gzip.open(archive_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            open(LOG_FILE, 'w').close()
            log_event(f"Архивация лога завершена: {archive_path}")
        except Exception as e:
            log_event(f"Ошибка ротации логов: {e}")

def get_last_logs(lines: int = 15) -> str:
    if not os.path.exists(LOG_FILE):
        return "Лог-файл пуст."
    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            return "".join(all_lines[-lines:])
    except Exception as e:
        return f"Ошибка чтения лога: {e}"

def get_status_report() -> str:
    uptime_sec = int(time.time() - START_TIME)
    uptime_str = f"{uptime_sec // 3600}ч {(uptime_sec % 3600) // 60}м {uptime_sec % 60}с"
    bat_pct, bat_stat = get_battery_info()
    bat_str = f"{bat_pct}% ({bat_stat})" if bat_pct is not None else "N/A"
    guard_str = "🟢 АКТИВЕН" if GUARD_ACTIVE else "⚪ ОТКЛЮЧЕН"

    return (
        f"🟢 <b>УЗЕЛ «АНТИ-ВАВИЛОН» ОНЛАЙН</b>\n\n"
        f"• <b>Частота:</b> {CURRENT_FREQ}\n"
        f"• <b>Аптайм:</b> {uptime_str}\n"
        f"• <b>Батарея:</b> {bat_str}\n"
        f"• <b>Охрана периметра:</b> {guard_str}\n"
        f"• <b>Каналы:</b> TG, Email, SMS (Активны)\n"
        f"• <b>Контур:</b> Око Видео v2.6 (Photo + Video + Motion Guard)"
    )

def tg_listener_loop():
    global CURRENT_FREQ, GUARD_ACTIVE
    if not os.path.exists(TG_TOKEN_FILE):
        return
    token = open(TG_TOKEN_FILE).read().strip()
    offset = 0

    while True:
        try:
            url = f"https://api.telegram.org/bot{token}/getUpdates?offset={offset}&timeout=20"
            resp = requests.get(url, timeout=25)
            if resp.status_code == 200:
                data = resp.json()
                for update in data.get('result', []):
                    offset = update['update_id'] + 1
                    msg = update.get('message', {})
                    text = msg.get('text', '').strip()
                    chat_id = str(msg.get('chat', {}).get('id', ''))

                    if not text:
                        continue

                    if text in ['/status', '/start']:
                        send_telegram(get_status_report(), custom_chat_id=chat_id)
                    elif text.startswith('/freq'):
                        parts = text.split()
                        if len(parts) > 1:
                            CURRENT_FREQ = f"{parts[1]} Hz"
                            log_event(f"Частота изменена на {CURRENT_FREQ}")
                            send_telegram(f"✅ Частота переключена на <b>{CURRENT_FREQ}</b>", custom_chat_id=chat_id)
                        else:
                            send_telegram(f"🌊 Текущая частота: <b>{CURRENT_FREQ}</b>", custom_chat_id=chat_id)
                    elif text == '/snap':
                        send_telegram("📸 Снимок с основной камеры...", custom_chat_id=chat_id)
                        threading.Thread(target=take_photo_and_send, args=(0, chat_id, "Основная"), daemon=True).start()
                    elif text == '/snap_front':
                        send_telegram("📸 Снимок с фронтальной камеры...", custom_chat_id=chat_id)
                        threading.Thread(target=take_photo_and_send, args=(1, chat_id, "Фронтальная"), daemon=True).start()
                    elif text == '/video':
                        send_telegram("🎥 Запись видео 5 сек с основной камеры...", custom_chat_id=chat_id)
                        threading.Thread(target=record_video_and_send, args=(0, chat_id, "Основная", 5), daemon=True).start()
                    elif text == '/video_front':
                        send_telegram("🎥 Запись видео 5 сек с фронтальной камеры...", custom_chat_id=chat_id)
                        threading.Thread(target=record_video_and_send, args=(1, chat_id, "Фронтальная", 5), daemon=True).start()
                    elif text == '/guard on':
                        GUARD_ACTIVE = True
                        log_event("Охрана периметра ВКЛЮЧЕНА оператором")
                        send_telegram("🛡 <b>Охрана периметра ВКЛЮЧЕНА.</b>\nДатчик движения активен. При смещении узла будет сделан снимок и поднят сигнал тревоги.", custom_chat_id=chat_id)
                    elif text == '/guard off':
                        GUARD_ACTIVE = False
                        log_event("Охрана периметра ВЫКЛЮЧЕНА оператором")
                        send_telegram("⚪ <b>Охрана периметра ОТКЛЮЧЕНА.</b>", custom_chat_id=chat_id)
                    elif text == '/log':
                        logs = get_last_logs(15)
                        send_telegram(f"📋 <b>Последние события лога:</b>\n<pre>{logs}</pre>", custom_chat_id=chat_id)
                    elif text == '/test':
                        send_telegram("🧪 Тест обратной связи: Узел активен и слушает команды.", custom_chat_id=chat_id)
        except Exception:
            time.sleep(5)
        time.sleep(1)

def motion_sensor_guard_loop():
    global GUARD_ACTIVE
    last_alert_time = 0

    while True:
        if GUARD_ACTIVE:
            try:
                res = subprocess.run(['termux-sensor', '-s', 'accelerometer', '-n', '1'], capture_output=True, text=True, timeout=4)
                if res.returncode == 0 and res.stdout.strip():
                    sensor_data = json.loads(res.stdout)
                    acc_values = None
                    for k, v in sensor_data.items():
                        if 'values' in v:
                            acc_values = v['values']
                            break
                    if acc_values and len(acc_values) >= 3:
                        x, y, z = acc_values[0], acc_values[1], acc_values[2]
                        mag = math.sqrt(x*x + y*y + z*z)
                        diff = abs(mag - 9.8)

                        if diff > 2.8:
                            current_time = time.time()
                            if current_time - last_alert_time > 15:
                                last_alert_time = current_time
                                alert_msg = f"🚨 <b>ТРЕВОГА ПЕРИМЕТРА: ДВИЖЕНИЕ УЗЛА!</b>\nСмещение: {diff:.2f} m/s²\nВремя: {time.strftime('%H:%M:%S')}"
                                log_event(f"ТРЕВОГА ПЕРИМЕТРА: Зафиксировано смещение узла (diff={diff:.2f})")
                                send_telegram(alert_msg)
                                send_email("ТРЕВОГА ПЕРИМЕТРА", f"<h3 style='color:red;'>Узел был сдвинут или поднят!</h3><p>{alert_msg}</p>")
                                send_sms(f"ТРЕВОГА ПЕРИМЕТРА: Узел сдвинут! ({diff:.2f} m/s2)")

                                time.sleep(0.5)
                                caption = f"🚨 <b>НАРУШИТЕЛЬ ПЕРИМЕТРА</b>\nСнимок при фиксации движения\nВремя: {time.strftime('%H:%M:%S')}"
                                threading.Thread(target=take_photo_and_send, args=(1, None, "Фронтальная (Авто)", caption), daemon=True).start()
            except Exception:
                pass
            time.sleep(1)
        else:
            time.sleep(3)

def telemetry_and_guard_loop():
    reported_hours = set()
    low_bat_alerted = False
    crit_bat_alerted = False
    net_fail_count = 0
    net_alerted = False
    archived_today = False

    while True:
        now = time.localtime()

        # 1. Проверка доступности сети
        try:
            r = requests.get("https://api.telegram.org", timeout=5)
            if r.status_code < 500:
                net_fail_count = 0
                if net_alerted:
                    log_event("Связь с сетью восстановлена.")
                    send_sms("Сеть восстановлена. Узел в сети.")
                    net_alerted = False
        except Exception:
            net_fail_count += 1
            if net_fail_count >= 10 and not net_alerted:
                log_event("Сеть недоступна более 5 минут! Отправка аварийного SMS...")
                send_sms("ВНИМАНИЕ: Потеря внешней сети > 5 минут.")
                net_alerted = True

        # 2. Ротация логов в 00:00
        if now.tm_hour == 0 and now.tm_min == 0:
            if not archived_today:
                rotate_logs()
                archived_today = True
        else:
            archived_today = False

        # 3. Плановые сводки (09:00, 15:00, 21:00)
        if now.tm_hour in [9, 15, 21] and now.tm_min == 0:
            if now.tm_hour not in reported_hours:
                rep = get_status_report()
                log_event(f"Плановая сводка: {now.tm_hour}:00")
                send_telegram(f"📻 <b>Плановая сводка {now.tm_hour}:00</b>\n\n{rep}")
                send_email(f"Плановая сводка {now.tm_hour}:00", rep.replace('\n', '<br>'))
                reported_hours.add(now.tm_hour)
        else:
            if now.tm_hour not in [9, 15, 21]:
                reported_hours.clear()

        # 4. Мониторинг батареи
        bat_pct, bat_stat = get_battery_info()
        if bat_pct is not None:
            if bat_pct <= 10 and not crit_bat_alerted:
                trigger_alert(f"КРИТИЧЕСКИЙ РАЗРЯД: {bat_pct}% ({bat_stat}). Финальный SOS-отчет.", critical=True)
                crit_bat_alerted = True
            elif bat_pct <= 20 and not low_bat_alerted:
                trigger_alert(f"Низкий заряд батареи: {bat_pct}% ({bat_stat})", critical=False)
                low_bat_alerted = True
            elif bat_pct > 25:
                low_bat_alerted = False
                crit_bat_alerted = False

        time.sleep(30)

log_event("Инициализация узла Анти-Вавилон v2.6 (Око Видео + Motion Guard)")
send_telegram("🟢 <b>Узел v2.6 активирован (Око Видео).</b>\nКоманды: <code>/video</code>, <code>/video_front</code>, <code>/snap</code>, <code>/guard on</code>, <code>/status</code>")

threading.Thread(target=tg_listener_loop, daemon=True).start()
threading.Thread(target=motion_sensor_guard_loop, daemon=True).start()
threading.Thread(target=telemetry_and_guard_loop, daemon=True).start()

try:
    while True:
        time.sleep(60)
except KeyboardInterrupt:
    log_event("Штатная остановка оператором")
    send_telegram("🛑 Узел штатно остановлен оператором.")

# Команды стрима
# /stream on  -> tmux new-window -t antivavilon:1 -n stream '~/AntiVavilon/streamer.sh'
# /stream off -> tmux kill-window -t antivavilon:1

# Модуль авто-приема треков в плейлист
@bot.message_handler(content_types=['audio', 'document'])
def handle_audio(message):
    try:
        file_info = None
        file_name = None
        
        if message.audio:
            file_info = bot.get_file(message.audio.file_id)
            file_name = message.audio.file_name or f"track_{message.audio.file_id[:8]}.mp3"
        elif message.document and message.document.mime_type and 'audio' in message.document.mime_type:
            file_info = bot.get_file(message.document.file_id)
            file_name = message.document.file_name or f"track_{message.document.file_id[:8]}.mp3"
            
        if file_info and file_name:
            downloaded_file = bot.download_file(file_info.file_path)
            playlist_dir = os.path.expanduser('~/AntiVavilon/playlist')
            os.makedirs(playlist_dir, exist_ok=True)
            save_path = os.path.join(playlist_dir, file_name)
            
            with open(save_path, 'wb') as f:
                f.write(downloaded_file)
                
            bot.reply_to(message, f"🎵 <b>Трек принят в плейлист!</b>\nФайл: <code>{file_name}</code>\nВключен в ротацию 432 Гц.")
            log_event(f"Новый трек добавлен в плейлист: {file_name}")
    except Exception as e:
        log_event(f"Ошибка сохранения трека: {e}")
        bot.reply_to(message, f"❌ Ошибка при сохранении трека: {e}")

@bot.message_handler(commands=['stream_on'])
def cmd_stream_on(message):
    os.system("tmux new-window -t antivavilon -n rtmp_stream '~/AntiVavilon/streamer.sh' 2>/dev/null")
    bot.reply_to(message, "📡 <b>24/7 LIVE-трансляция запущена!</b>\nЭфир «Радио-102» ушел в канал.")
    log_event("Запущен RTMP-стрим через бот")

@bot.message_handler(commands=['stream_off'])
def cmd_stream_off(message):
    os.system("tmux kill-window -t antivavilon:rtmp_stream 2>/dev/null")
    bot.reply_to(message, "⏹️ <b>LIVE-трансляция остановлена.</b>\nРесурсы процессора высвобождены.")
    log_event("Остановлен RTMP-стрим через бот")
