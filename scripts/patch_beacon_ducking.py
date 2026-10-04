import re

path = "/data/data/com.termux/files/home/AntiVavilon/tubeteika_cron_scheduler.py"
with open(path, "r", encoding="utf-8") as f:
    code = f.read()

# Проверяем наличие импорта subprocess
if "import subprocess" not in code:
    code = "import subprocess\n" + code

old_func_pattern = r"async def prepare_and_verify_beacon\(\):.*?os\.replace\(STAGING_FILE, CURRENT_FILE\).*?return True"
# Заменяем логику генерации: сначала edge-tts во временный raw голос, затем наложение подложки через ffmpeg
replacement = """async def prepare_and_verify_beacon():
    raw_voice = os.path.join(MEDIA_DIR, "00_RAW_VOICE_TEMP.mp3")
    bed_track = os.path.join(MEDIA_DIR, "music", "track_steppe_ambient_1.mp3")
    if not os.path.isfile(bed_track):
        bed_track = os.path.join(MEDIA_DIR, "music", "covers", "cover_piano_chill_2.mp3")

    success = await generate_beacon_file(raw_voice)
    if not success or not os.path.isfile(raw_voice) or os.path.getsize(raw_voice) < 15000:
        return False

    # Пре-рендер подложки под голос (Ducking на -14dB)
    if os.path.isfile(bed_track):
        cmd = [
            "ffmpeg", "-y", "-i", raw_voice, "-i", bed_track,
            "-filter_complex",
            "[1:a]volume=0.18[bg]; [0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[out]",
            "-map", "[out]", "-ar", "44100", "-ac", "2", "-b:a", "128k", STAGING_FILE
        ]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode != 0 or not os.path.isfile(STAGING_FILE):
            os.replace(raw_voice, STAGING_FILE)
    else:
        os.replace(raw_voice, STAGING_FILE)

    if os.path.isfile(STAGING_FILE) and os.path.getsize(STAGING_FILE) > 15000:
        os.replace(STAGING_FILE, CURRENT_FILE)
        if os.path.isfile(raw_voice):
            try: os.remove(raw_voice)
            except: pass
        return True
    return False"""

code = re.sub(r"async def prepare_and_verify_beacon\(\):.*?return True", replacement, code, flags=re.DOTALL)

with open(path, "w", encoding="utf-8") as f:
    f.write(code)
print("Модуль ducking-подложки успешно интегрирован в планировщик маяка!")
