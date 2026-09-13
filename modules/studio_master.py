import sys
import subprocess
from pathlib import Path

WORKDIR = Path.home() / "AntiVavilon" / "studio"
OUT_DIR = WORKDIR / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)

class Radio102ProductionEngine:
    @staticmethod
    def pitch_to_432hz(input_music: Path, output_music: Path):
        factor = 432.0 / 440.0
        cmd = [
            "ffmpeg", "-y", "-i", str(input_music),
            "-af", f"asetrate=44100*{factor},aresample=44100",
            "-c:a", "pcm_s16le",
            str(output_music)
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def produce_show_or_ad(self, voice_file: str, music_bg_file: str, show_title: str) -> Path:
        v_path = Path(voice_file)
        m_path = Path(music_bg_file)
        if not v_path.exists(): raise FileNotFoundError(f"Voice not found: {v_path}")
        if not m_path.exists(): raise FileNotFoundError(f"Music not found: {m_path}")

        m_432 = WORKDIR / "music" / f"pitch432_{m_path.name}"
        print(f"🎛️ 1. Pitch-Shift 432 Hz: {m_path.name}...")
        self.pitch_to_432hz(m_path, m_432)

        out_audio = OUT_DIR / f"{show_title}_432hz_master.mp3"
        out_video = OUT_DIR / f"{show_title}_432hz_broadcast.mp4"

        print("🎙️ 2. Сведение дорожек и сайдчейн-дакинг...")
        # [1:a]=музыка сжимается сигналом голоса [0:a], затем микшируется с голосом
        filter_complex = (
            "[1:a][0:a]sidechaincompress=threshold=0.08:ratio=4:attack=20:release=300[ducked_bg];"
            "[0:a][ducked_bg]amix=inputs=2:weights=1.0 0.4:dropout_transition=2,loudnorm=I=-14:LRA=7:TP=-1.5[final_audio]"
        )

        cmd_mix = [
            "ffmpeg", "-y",
            "-i", str(v_path),
            "-i", str(m_432),
            "-filter_complex", filter_complex,
            "-map", "[final_audio]",
            "-c:a", "libmp3lame", "-b:a", "320k",
            str(out_audio)
        ]
        subprocess.run(cmd_mix, check=True)
        print(f"✅ Мастер-аудио готово: {out_audio}")

        print("🎬 3. Рендеринг видео для студийного экрана...")
        vis_filter = (
            "[0:a]showwaves=s=1280x720:mode=cline:colors=0x38bdf8|0x0284c7:scale=sqrt,"
            "format=yuv420p,"
            f"drawtext=text='RADIO 102 FM // 432 Hz':fontcolor=white:fontsize=40:x=50:y=50,"
            f"drawtext=text='{show_title.upper()}':fontcolor=0x00f0ff:fontsize=32:x=50:y=100,"
            "drawtext=text='A18 BROADCAST STUDIO':fontcolor=0xa7f3d0:fontsize=24:x=50:y=h-60[v]"
        )
        cmd_video = [
            "ffmpeg", "-y",
            "-i", str(out_audio),
            "-filter_complex", "".join(vis_filter),
            "-map", "[v]",
            "-map", "0:a",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            str(out_video)
        ]
        subprocess.run(cmd_video, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ Студийный эфир скомпилирован: {out_video}")
        return out_video