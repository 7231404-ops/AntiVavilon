import os
import sys
import asyncio
import aiosqlite
import edge_tts
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from app.config_paths import Paths

CONTENT_DB = Paths.BASE / "content.db"
SCRIPT_PATH = Paths.BASE / "data" / "bard_script.txt"
OUTPUT_AUDIO = Paths.BASE / "music" / "hits" / "bard_pilot.mp3"

async def generate_bard_voice():
    # 1. Чтение сценария
    if not SCRIPT_PATH.exists():
        print(f"❌ Ошибка: Файл сценария не найден по пути {SCRIPT_PATH}")
        return

    with open(SCRIPT_PATH, "r", encoding="utf-8") as f:
        text = f.read().strip()

    print("🎙 Запуск нейросетевого движка Барда (DmitryNeural)...")
    
    # 2. Генерация аудио через edge-tts
    try:
        communicate = edge_tts.Communicate(text, "ru-RU-SvetlanaNeural")
        await communicate.save(str(OUTPUT_AUDIO))
        print(f"✅ Аудиофайл успешно сгенерирован: {OUTPUT_AUDIO}")
    except Exception as e:
        print(f"❌ Критический сбой синтеза речи: {e}")
        return

    # 3. Обновление статуса эпизода в базе данных content.db
    try:
        async with aiosqlite.connect(CONTENT_DB) as db:
            # Ищем наш пилотный выпуск по ключевым словам в топике
            async with db.execute("SELECT id, num FROM episodes WHERE topic LIKE '%Цифровой Бард%' LIMIT 1") as cursor:
                episode = await cursor.fetchone()
            
            if episode:
                ep_id, ep_num = episode
                await db.execute("UPDATE episodes SET status = 'approved' WHERE id = ?", (ep_id,))
                await db.commit()
                print(f"✅ Статус Эпизода №{ep_num} в СУБД обновлен на [ APPROVED ] (Утвержден к эфиру).")
            else:
                print("⚠️ Предупреждение: Эпизод 'Цифровой Бард' не найден в таблице episodes.")
    except Exception as e:
        print(f"❌ Ошибка обновления статуса в БД: {e}")

if __name__ == "__main__":
    asyncio.run(generate_bard_voice())
