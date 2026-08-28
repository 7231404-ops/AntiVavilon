import asyncio
import os
import edge_tts

SEVEN_LANG_GRID = [
    # 1. Қазақша
    (
        "lang_01_kk_kazakh.mp3",
        "Радио-102 толқынында! Қостанай қаласы мен Қазақстанның цифрлық хабы. Сенімді көлік логистикасы және сапалы сазды әуендер.",
        "kk-KZ-AigulNeural"
    ),
    # 2. Русский
    (
        "lang_02_ru_russian.mp3",
        "В эфире цифровая радиостанция Радио-102! Город Костанай, A18 Systems. Твердые факты, суверенные технологии и непрерывная музыка.",
        "ru-RU-DmitryNeural"
    ),
    # 3. English
    (
        "lang_03_en_english.mp3",
        "Welcome to Radio-102! A18 Systems digital broadcast from Kostanay, Kazakhstan. Sovereign technology, transit logistics, and non-stop music.",
        "en-US-BrianNeural"
    ),
    # 4. 中文 (Chinese)
    (
        "lang_04_zh_chinese.mp3",
        "欢迎收听102广播电台！哈萨克斯坦科斯塔奈A18系统国际铁路枢纽。连接中欧班列，保障安全运输与高效物流。",
        "zh-CN-YunxiNeural"
    ),
    # 5. Türkçe (Turkish)
    (
        "lang_05_tr_turkish.mp3",
        "Radyo-102'ye hoş geldiniz! Kazakistan Kostanay A18 Sistemleri. Trans-Hazar uluslararası taşımacılık koridoru ve kesintisiz dijital yayın.",
        "tr-TR-AhmetNeural"
    ),
    # 6. Deutsch (German)
    (
        "lang_06_de_german.mp3",
        "Willkommen bei Radio-102! A18 Systems digitales Rundfunknetz aus Kostanay, Kasachstan. Höchste Präzision, Logistik und Innovation.",
        "de-DE-ConradNeural"
    ),
    # 7. Español (Spanish)
    (
        "lang_07_es_spanish.mp3",
        "¡Bienvenidos a Radio-102! Emisión digital de A18 Systems desde Kostanay, Kazajistán. Tecnología soberana, transporte y buena música.",
        "es-ES-AlvaroNeural"
    )
]

async def build_all_languages():
    print("\n🌐 [Радио-102 Global] Генерация 7 языков эфира...")
    for filename, text, voice in SEVEN_LANG_GRID:
        path = os.path.join("media/radio", filename)
        lang_code = voice.split('-')[0].upper()
        print(f" • [{lang_code}] {filename} ({voice})...")
        try:
            comm = edge_tts.Communicate(text, voice)
            await comm.save(path)
        except Exception as e:
            print(f"   Ошибка: {e}")
    print("\n✅ Полный 7-язычный пакет Радио-102 готов к эфиру!\n")

if __name__ == "__main__":
    asyncio.run(build_all_languages())
