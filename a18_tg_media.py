#!/usr/bin/env python3
import os, sys, subprocess, json

MAX_BYTES = 45 * 1024 * 1024

def compress_video_if_needed(input_path):
    if not os.path.exists(input_path):
        print(f"[-] Файл не найден: {input_path}")
        return None
    if os.path.getsize(input_path) <= MAX_BYTES:
        return input_path

    print(f"[*] Видео {os.path.getsize(input_path)/(1024*1024):.1f} МБ > 45 МБ. Сжимаем...")
    out_dir = os.path.join(os.path.dirname(input_path), "compressed")
    os.makedirs(out_dir, exist_ok=True)
    output_path = os.path.join(out_dir, f"opt_{os.path.basename(input_path)}")

    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-c:v", "libx264", "-crf", "28", "-preset", "ultrafast",
        "-c:a", "copy", output_path
    ]
    ret = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if ret.returncode == 0 and os.path.exists(output_path):
        print(f"[+] Сжато: {os.path.getsize(output_path)/(1024*1024):.1f} МБ -> {output_path}")
        return output_path
    return input_path

def send_video(token, chat_id, video_path, caption=""):
    target_video = compress_video_if_needed(video_path)
    if not target_video:
        return False
    cmd = [
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{token}/sendVideo",
        "-F", f"chat_id={chat_id}",
        "-F", f"caption={caption}",
        "-F", f"video=@{target_video}"
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        data = json.loads(res.stdout)
        if data.get("ok"):
            print(f"[+] Успешно доставлено в TG (ID сообщения: {data['result']['message_id']})")
            return True
        print(f"[-] Ошибка TG API: {data}")
        return False
    except Exception as e:
        print(f"[-] Ошибка ответа: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) >= 4:
        send_video(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
