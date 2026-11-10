from gtts import gTTS
import subprocess
from pathlib import Path

text = (
    "Колониальный Дели... Попытка уничтожить ядовитых кобр... План: свести популяцию к нулю... "
    "Власти ввели награду за каждую мёртвую змею... "
    "Результат... кобр стало выгоднее разводить, чем ловить... Популяция выросла в десять раз... "
    "Перенос на современные системы... KPI по числу лидов генерирует мусорный трафик... "
    "KPI по количеству звонков — порождает спам по базе... "
    "Закон систем... оптимизируется метрика... а не цель."
)

out = Path.home() / "AntiVavilon/content/audio/cobra_32s.mp3"
final = Path.home() / "AntiVavilon/content/audio/cobra_final_32s.mp3"
gTTS(text=text, lang='ru', slow=False).save(str(out))

# 1 сек тишины в начале и в конце под запись экрана
subprocess.run(
    f'ffmpeg -y -f lavfi -i anullsrc=r=44100:cl=stereo -t 1 -i {out} -f lavfi -i anullsrc=r=44100:cl=stereo -t 1 '
    f'-filter_complex "[0:a][1:a][2:a]concat=n=3:v=0:a=1" -b:a 128k {final} -loglevel quiet',
    shell=True, check=True
)
print(f"[✓] Готово: {final}")
