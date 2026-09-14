import os
import sqlite3
from datetime import datetime
try:
    from gtts import gTTS
except ImportError:
    os.system("pip install gTTS")
    from gtts import gTTS

def create_news_audio():
    today_str = "14 сентября 2026 года"
    news_text = (
        f"Здравствуйте! В эфире радио 'Тюбитейка' утренняя сводка новостей и прогноз погоды для Костаная на понедельник, {today_str}. "
        "Погода в городе: Утром в Костанае облачно с прояснениями, температура воздуха 11 градусов тепла. "
        "В дневные часы ожидается умеренно теплая осенняя погода, столбики термометров поднимутся до 16-18 градусов при северо-западном ветре до 4-8 метров в секунду. "
        "Ночью ясно, похолодает до плюс 8 градусов. "
        "Городские события: Коммунальные службы Костаная вышли на финальный этап подготовки к отопительному сезону — предприятие КТЭК завершает заполнение магистральных сетей сетевой водой для проверки циркуляции. "
        "Аграрные предприятия Костанайской области на старте недели форсируют прямой обмолот яровой пшеницы на участках с оптимальной влажностью колоса. "
        "Дорожная полиция города несет усиленное дежурство возле школ и перекрестков в утренние часы пик. "
        "Оставайтесь на волне гармонии радио 'Тюбитейка' на частоте 432 Герца и продуктивной вам рабочей недели!"
    )
    output_dir = os.path.expanduser("~/AntiVavilon/media")
    os.makedirs(output_dir, exist_ok=True)
    mp3_path = os.path.join(output_dir, "03_news_kostanay_ru.mp3")
    print("🎙 Синтез утреннего выпуска на 14 сентября...")
    tts = gTTS(text=news_text, lang='ru', slow=False)
    tts.save(mp3_path)
    print(f"✅ Файл успешно перезаписан: {mp3_path}")
    db_path = os.path.expanduser("~/AntiVavilon/tubeteika_admin.db")
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{timestamp}] Обновлен 03_news_kostanay_ru.mp3 | Погода: +18°C, перем. облачность | Старт недели, опрессовка КТЭК, страда"
            cursor.execute('INSERT INTO logs (event) VALUES (?)', (log_entry,))
            conn.commit()
            conn.close()
            print("✅ Запись в tubeteika_admin.db")
        except Exception as e:
            print(f"⚠️ Ошибка БД: {e}")

if __name__ == "__main__":
    create_news_audio()
