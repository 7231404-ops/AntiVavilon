import os
import asyncio

async def build_video_post(audio_path: str, output_video_path: str, script_text: str = "") -> bool:
    """
    Легковесная асинхронная сборка 1080x1080 MP4 для Termux (с лимитом потоков CPU).
    """
    bg_video = "media/video/stage_bg.mp4"
    avatar_img = "media/images/dj_cover.png"

    if not (os.path.exists(bg_video) and os.path.exists(avatar_img)):
        print("[VideoBuilder] Использование базового профиля рендеринга...")
        cmd = [
            "ffmpeg", "-y", "-threads", "2",
            "-f", "lavfi", "-i", "color=c=0x111118:s=1080x1080:r=25",
            "-i", audio_path,
            "-c:v", "libx264", "-preset", "ultrafast",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest", output_video_path
        ]
    else:
        print("[VideoBuilder] Сборка MP4 (Фон + Аватар + Звук) с лимитом потоков CPU...")
        cmd = [
            "ffmpeg", "-y", "-threads", "2",
            "-stream_loop", "-1", "-i", bg_video,
            "-i", avatar_img,
            "-i", audio_path,
            "-filter_complex", "[0:v]scale=1080:1080[bg];[1:v]scale=400:400[avatar];[bg][avatar]overlay=(W-w)/2:(H-h)/2[outv]",
            "-map", "[outv]", "-map", "2:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest", output_video_path
        ]

    try:
        process = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL
        )
        await process.communicate()
        if process.returncode == 0 and os.path.exists(output_video_path):
            print(f"[VideoBuilder] ✅ MP4 ролик создан: {output_video_path}")
            return True
    except Exception as e:
        print(f"[VideoBuilder Error] {e}")

    return False
