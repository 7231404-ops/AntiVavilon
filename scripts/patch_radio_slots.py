from pathlib import Path
import datetime, re

script_path = Path.home() / "AntiVavilon/scripts/build_radio_client.py"
if not script_path.exists():
    print(f"[!] Нет файла {script_path}")
    exit(1)

content = script_path.read_text(encoding="utf-8")

marker = "female_sovereignty_bridge"
if marker in content:
    print("[=] Слот уже вшит")
    exit(0)

slot_code = '''
# --- [SLOT: 12:00 / 18:00 - Суверенный тыл (female_sovereignty_bridge)] ---
import datetime
current_hour = datetime.datetime.now().hour
female_bridge_text = (
    " Внимание контура. Разбор полевой воронки. "
    "Женская аудитория сейчас в ядре Вавилона: синдром я все тяну сама. "
    "Гиперконтроль в семье работает как гиперконтроль в сокетах — вызывает глухую блокировку системы. "
    "Чем сильнее давишь на узел-партнер, тем глубже он уходит в пассивность. "
    "Вавилон учит нас воевать за правоту внутри тыла, вместо укрепления тыла. "
    "Сила контура начинается там где возвращаешь право на паузу. "
    "Когда тыл суверенен, внешний шторм бессилен."
)
if current_hour in [12, 18]:
    text_client += female_bridge_text
# --- [END SLOT] ---
'''

# Вшиваем сразу после формирования text_client
content = re.sub(
    r'(text_client\s*=\s*\(.*?\n\s*\))',
    r'\1\n' + slot_code,
    content,
    flags=re.DOTALL
)

script_path.write_text(content, encoding="utf-8")
print("[✓] Слот 12:00/18:00 вшит в build_radio_client.py")
