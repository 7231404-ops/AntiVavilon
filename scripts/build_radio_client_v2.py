import os, json, urllib.request
from gtts import gTTS
AUDIO_DIR=os.path.expanduser("~/AntiVavilon/content/audio")
RADIO_DIR=os.path.expanduser("~/AntiVavilon/content/radio")
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(RADIO_DIR, exist_ok=True)

try:
  data=json.loads(urllib.request.urlopen("https://wttr.in/Kostanay?format=j1", timeout=5).read().decode())
  temp=data['current_condition'][0]['temp_C']
except: temp="13"

text = (
f"Костанай на связи. За бортом {temp} градусов. "
"Внимание. Банки жмут лимиты. Каждая транзакция под колпаком. "
"Держать все на карте. Значит отдать контроль системе. "
"Анти-Вавилон держит выход. Наличный расчет. Закрытые Пи-Ту-Пи сделки. Без следа в банках. "
"Казна узла обеспечена. Нужен чистый вывод без блокировок. Пиши диспетчеру узла. "
"Не храни лишнее в системе. Выходи в реальность."
)
print(text)
tts=gTTS(text=text, lang='ru', slow=False)
out=os.path.join(AUDIO_DIR, "03_radio_client_ru.mp3")
tts.save(out)
# в ротацию
import shutil
shutil.copy(out, os.path.join(RADIO_DIR, "03_radio_client_ru.mp3"))
print(f"[✓] {out} {os.path.getsize(out)} байт")
