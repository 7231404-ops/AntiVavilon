from pathlib import Path
from pydub import AudioSegment

out = Path.home() / "AntiVavilon/content/audio/cobra_32s.mp3"
final = Path.home() / "AntiVavilon/content/audio/cobra_final_32s.mp3"

print(f"[*] Исходник: {out.stat().st_size//1024}KB")
audio = AudioSegment.from_mp3(out)
silence = AudioSegment.silent(duration=1000)  # 1 сек тишины
result = silence + audio + silence
result.export(final, format="mp3", bitrate="128k")
print(f"[✓] Готово: {final} — {len(result)/1000:.1f} сек")
