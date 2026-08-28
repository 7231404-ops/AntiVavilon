import asyncio
import edge_tts
import os

TRACKS = [
    ("media/output/01_jingle_radio102_ru.mp3", "Внимание! В эфире Радио-102. Главная цифровая радиостанция Костаная. Только твердые факты и хорошая музыка!", "ru-RU-DmitryNeural"),
    ("media/output/02_jingle_radio102_kk.mp3", "Радио-102 толқынында! Қостанай қаласы мен облыс жаңалықтары. Бізбен бірге болыңыздар!", "kk-KZ-AigulNeural"),
    ("media/output/03_sovereign_engineer.mp3", "Радио-102. МОРГ согласовывал документ 47 дней. A18 Systems решила задачу за 0.2 секунды. Суверенный Инженер спросил: А что именно здесь нельзя было автоматизировать?", "ru-RU-DmitryNeural"),
    ("media/output/04_gift_sergey_petrovich.mp3", "Праздничный эфир Радио-102! Персональное поздравление для Сергея Петровича Давыдова с успешным развертыванием ядра A18 Kernel v2 в Костанае!", "ru-RU-DmitryNeural"),
    ("media/output/05_ktj_fuel_report.mp3", "Информационный выпуск. Узел КТЖ Костанай-1 и Mustang Депо завершили суточный цикл. Чистый финансовый эффект составил 3 миллиона 500 тысяч тенге.", "ru-RU-DmitryNeural")
]

async def build_grid():
    os.makedirs("media/output", exist_ok=True)
    print("\n🎙 [Радио-102] Генерация 5 треков эфирной сетки...")
    for path, text, voice in TRACKS:
        print(f"• Генерация: {os.path.basename(path)} ({voice})...")
        comm = edge_tts.Communicate(text, voice)
        await comm.save(path)
    print("✅ Все 5 треков эфира готовы!\n")

if __name__ == "__main__":
    asyncio.run(build_grid())
