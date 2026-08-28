import re

file_path = '/data/data/com.termux/files/home/AntiVavilon/ai_auto_philosopher.py'

medicine_code = '''    {
        "name": "Звуковой Камертон (Музыка-Медицина)",
        "voice": "ru-RU-SvetlanaNeural", "rate": "-4%", "pitch": "-1Hz",
        "topics": [
            "Музыка — це не развлечение, це живая медицина. Звук на 432 Герца цепляет ту самую застрявшую внутри боль, которую ты годами в себе носил, и аккуратно вытаскивает её наружу.",
            "Когда отзывается душа на звук — це не случайность. Це резонанс! Настрой свой внутренний камертон, сбрось декорации и слушай, как меняется реальность."
        ]
    },'''

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

if "Звуковой Камертон" not in content:
    content = content.replace('CHARACTERS = [', 'CHARACTERS = [\n' + medicine_code)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("[✓ SUCCESS] Модуль 'Музыка как Медицина' интегрирован в генератор смыслов.")
