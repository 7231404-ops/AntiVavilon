import sys
import time
import random
import asyncio
import subprocess
import urllib.parse
from pathlib import Path
import requests
import edge_tts

BASE_DIR = Path.home() / "AntiVavilon"
MEDIA_DIR = BASE_DIR / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
SD_OUT = Path("/sdcard/Download")

VOICE_POOL = [
    "ru-RU-DmitryNeural",
    "ru-RU-SvetlanaNeural",
    "ru-RU-DariyaNeural"
]

def run_cmd(cmd: list):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[!] Ошибка FFmpeg/системы:\n{res.stderr}")
        sys.exit(1)

def generate_offline_frame(dest_path: Path, index: int, mode: str = "concept"):
    if mode == "brief":
        palettes = [
            ("0x0e1726", "0x00d2d3@0.3"),
            ("0x1e272e", "0xffa801@0.3"),
            ("0x182c61", "0x4bcffa@0.3")
        ]
    else:
        palettes = [
            ("0x0b0c10", "gold@0.25"),
            ("0x1a0933", "0x00ffcc@0.25"),
            ("0x081b26", "0xffa500@0.25"),
            ("0x121212", "0x00e5ff@0.3")
        ]
    bg, grid_col = palettes[index % len(palettes)]
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"color=c={bg}:s=720x1280:d=1",
        "-vf", f"drawgrid=width=72:height=72:thickness=2:color={grid_col},format=yuv420p",
        "-frames:v", "1", str(dest_path)
    ]
    run_cmd(cmd)

def fetch_frame(prompt: str, dest_path: Path, index: int, mode: str = "concept"):
    encoded = urllib.parse.quote(prompt)
    seed = random.randint(1000, 999999)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=720&height=1280&seed={seed}&nologo=true"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        res = requests.get(url, headers=headers, timeout=12)
        if res.status_code == 200 and len(res.content) > 2000:
            dest_path.write_bytes(res.content)
            print(f"      [+] Облачный кадр получен")
            return
    except Exception:
        pass
    print(f"      [*] Локальный процедурный кадр")
    generate_offline_frame(dest_path, index, mode)

async def _edge_request(text: str, dest_path: Path, voice: str):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(dest_path))

def probe_lead_voice() -> str:
    test_file = MEDIA_DIR / "probe_voice.mp3"
    for v in VOICE_POOL:
        try:
            asyncio.run(_edge_request("Тест связи", test_file, v))
            if test_file.exists() and test_file.stat().st_size > 500:
                test_file.unlink(missing_ok=True)
                return v
        except Exception:
            pass
    return "gtts"

def generate_voice(text: str, dest_path: Path, lead_voice: str):
    voices_to_try = [lead_voice] + [v for v in VOICE_POOL if v != lead_voice]
    if lead_voice == "gtts":
        run_cmd(["gtts-cli", text, "--lang", "ru", "--output", str(dest_path)])
        print("      [+] Резервный голос gTTS сгенерирован")
        return

    for idx, voice in enumerate(voices_to_try):
        for attempt in range(1, 3):
            try:
                asyncio.run(_edge_request(text, dest_path, voice))
                if dest_path.exists() and dest_path.stat().st_size > 1200:
                    print(f"      [+] Нейроголос {voice} успешно сгенерирован")
                    time.sleep(0.4)
                    return
            except Exception:
                if attempt == 1:
                    print(f"      [!] {voice} таймаут — повтор запроса...")
                    time.sleep(1.0)
                else:
                    print(f"      [!] {voice} отклонил 2 попытки.")

        if idx + 1 < len(voices_to_try):
            next_voice = voices_to_try[idx + 1]
            print(f"      [*] Переключаю голос на резервный → {next_voice}")

    print("      [!] Все нейроголоса исчерпаны. Переключение на локальный gTTS...")
    run_cmd(["gtts-cli", text, "--lang", "ru", "--output", str(dest_path)])
    print("      [+] Резервный голос gTTS сгенерирован")

def render_scene(clip_id: str, scene_idx: int, scene_data: dict, mode: str, lead_voice: str) -> Path:
    prompt = scene_data["prompt"]
    text = scene_data["text"]
    title = scene_data["title"]

    frame_path = MEDIA_DIR / f"{clip_id}_s{scene_idx}.jpg"
    voice_path = MEDIA_DIR / f"{clip_id}_s{scene_idx}.mp3"
    scene_mp4 = MEDIA_DIR / f"{clip_id}_s{scene_idx}.mp4"

    fetch_frame(prompt, frame_path, scene_idx, mode)
    generate_voice(text, voice_path, lead_voice)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(voice_path)],
        capture_output=True, text=True
    )
    duration = float(probe.stdout.strip()) + 1.0
    frames = int(duration * 25)
    safe_title = title.replace(":", "\\:").replace("'", "")

    if mode == "brief":
        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(frame_path),
            "-i", str(voice_path),
            "-f", "lavfi", "-i", f"sine=frequency=432:duration={duration}",
            "-filter_complex",
            f"[0:v]zoompan=z='min(zoom+0.0018,1.25)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280:fps=25,"
            f"drawtext=text='{safe_title}':fontsize=36:fontcolor=yellow:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h-260:box=1:boxcolor=black@0.6:boxborderw=8[v];"
            f"[2:a]volume=0.08,afade=t=in:ss=0:d=0.8,afade=t=out:st={duration-0.8}:d=0.8[tone];"
            f"[1:a]volume=1.0[voice];"
            f"[voice][tone]amix=inputs=2:duration=first[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            str(scene_mp4)
        ]
    else:
        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(frame_path),
            "-i", str(voice_path),
            "-f", "lavfi", "-i", f"sine=frequency=432:duration={duration}",
            "-f", "lavfi", "-i", f"sine=frequency=108:duration={duration}",
            "-f", "lavfi", "-i", f"anoisesrc=color=pink:sample_rate=44100:duration={duration}",
            "-filter_complex",
            f"[0:v]zoompan=z='min(zoom+0.0015,1.2)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280:fps=25,"
            f"drawtext=text='{safe_title}':fontsize=36:fontcolor=white:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h-240:box=1:boxcolor=black@0.5:boxborderw=10[v];"
            f"[2:a]volume=0.08[t432];"
            f"[3:a]volume=0.12[t108];"
            f"[4:a]lowpass=f=280,volume=0.04[noise];"
            f"[t432][t108][noise]amix=inputs=3:dropout_transition=0,afade=t=in:ss=0:d=1.2,afade=t=out:st={duration-1.2}:d=1.2[ambient];"
            f"[1:a]volume=1.05[voice];"
            f"[voice][ambient]amix=inputs=2:duration=first[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            str(scene_mp4)
        ]

    run_cmd(ffmpeg_cmd)
    return scene_mp4

def produce_clip(clip_data: dict):
    cid = clip_data["id"]
    mode = clip_data.get("mode", "concept")
    scenes = clip_data["scenes"]
    
    lead_voice = probe_lead_voice()
    print(f"\n[>>>] Производство [{mode.upper()}]: {cid} ({len(scenes)} сцен) | Диктор: {lead_voice}")

    scene_files = []
    for s_idx, sc in enumerate(scenes, 1):
        print(f"   -> Сцена {s_idx}/{len(scenes)}: {sc['title']}")
        sf = render_scene(cid, s_idx, sc, mode, lead_voice)
        scene_files.append(sf)

    concat_file = MEDIA_DIR / f"{cid}_concat.txt"
    with open(concat_file, "w") as f:
        for sf in scene_files:
            f.write(f"file '{sf}'\n")

    final_mp4 = MEDIA_DIR / f"{cid}.mp4"
    run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(final_mp4)])

    export_dest = SD_OUT / f"{cid}.mp4"
    run_cmd(["cp", str(final_mp4), str(export_dest)])
    print(f"[✓] Успешно собран: {export_dest}")

if __name__ == "__main__":
    batch = [
        {
            "id": "Radio102_Brief_Kostanay",
            "mode": "brief",
            "scenes": [
                {
                    "prompt": "Morning city view Kostanay modern clean architectural street sunrise 8k",
                    "text": "Сводка дня. Радио сто два. В Костанае установилась комфортная осенняя погода без осадков.",
                    "title": "СВОДКА ДНЯ | РАДИО-102"
                },
                {
                    "prompt": "Golden autumn trees city park sunny weather calm breeze 8k",
                    "text": "Днём температура воздуха держится в пределах нормы. В городе сохраняется спокойный рабочий ритм.",
                    "title": "ПОГОДА И ГОРОД"
                },
                {
                    "prompt": "Youth engineering team ship modeling contest victory celebration gold medal",
                    "text": "Костанайские школьники одержали уверенную победу на республиканской гимназиаде по судомодельному спорту.",
                    "title": "ДОСТИЖЕНИЯ"
                },
                {
                    "prompt": "Peaceful city horizon dusk golden sky harmony calm street lights",
                    "text": "Радио сто два. Центр твоего равновесия. Оставайтесь на нашей частоте.",
                    "title": "РАДИО-102 | В ЭФИРЕ"
                }
            ]
        },
        {
            "id": "Radio102_Ep12_ResonanceField",
            "mode": "concept",
            "scenes": [
                {
                    "prompt": "Sacred geometry resonance field glowing golden frequency lines 432 Hz 8k",
                    "text": "Радио сто два. Исходное резонансное поле восстанавливает природную меру.",
                    "title": "РЕЗОНАНСНОЕ ПОЛЕ"
                },
                {
                    "prompt": "Center of cosmic balance zero point energy calm light glowing",
                    "text": "Точка покоя. Волна четыреста тридцать два герца убирает наведённый шум.",
                    "title": "432 ГЦ | ТОЧКА НУЛЯ"
                },
                {
                    "prompt": "Solar dawn breaking through digital grid cosmic awakening peaceful harmony",
                    "text": "Чистый эфир. Радио сто два. Твой внутренний ориентир.",
                    "title": "АНТИВАВИЛОН"
                }
            ]
        }
    ]

    for item in batch:
        produce_clip(item)
    print("\n[★] Пакетная сборка завершена!")
