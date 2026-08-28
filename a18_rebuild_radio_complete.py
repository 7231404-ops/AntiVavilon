import asyncio
import os
import glob
import subprocess
import edge_tts

RADIO_DIR = os.path.expanduser("~/AntiVavilon/media/radio")
TEMP_DIR = os.path.join(RADIO_DIR, "temp_gen")
os.makedirs(RADIO_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# 1. МНОГОГОЛОСЫЕ СПЕКТАКЛИ ТРУППЫ
SPECTACLES = [
    {
        "out": "01_СПЕКТАКЛЬ_Кухонный_совет_Самовар_Холодильник.mp3",
        "lines": [
            ("В эфире Радио-102 кухонный совет физиков! У микрофона Старый Самовар.", "ru-RU-DmitryNeural"),
            ("Guten Tag! Ich bin der Kühlschrank. Das zweite Gesetz der Thermodynamik besagt: Wärme fließt niemals von selbst von kalt zu warm!", "de-DE-ConradNeural"),
            ("Дұрыс айтасың, мұздатқыш! А я, Медный Чайник, говорю: пока пар под давлением кипит, чай остывать не собирается!", "kk-KZ-AigulNeural"),
            ("Вот так на простой кухне в Костанае мы и доказали закон сохранения энергии! Слушайте Радио-102!", "ru-RU-DmitryNeural")
        ]
    },
    {
        "out": "02_СПЕКТАКЛЬ_Совет_Трикстеров_Насреддин_Алдар_Иван.mp3",
        "lines": [
            ("Международный клуб трикстеров на Радио-102! У микрофона Светлана.", "ru-RU-SvetlanaNeural"),
            ("Merhaba dostlar! Akıl paradan üstündür. Sıfır artı sıfır eşittir bir, çünkü en великий kazanç akıldır!", "tr-TR-AhmetNeural"),
            ("Бәрекелді, Қожанасыр! Алдар-Көсе де соны айтады: байдың алтынын емес, ақылын алған ұтады!", "kk-KZ-DauletNeural"),
            ("А я, Иван-Дурак, скажу проще: пока умники сорок семь дней спорили, печь на автопилоте сама в Костанай приехала!", "ru-RU-DmitryNeural")
        ]
    },
    {
        "out": "03_СПЕКТАКЛЬ_Шелковый_Путь_Китайский_Чай_Рельс.mp3",
        "lines": [
            ("Транзитный экспресс Радио-102. Коридор Китай – Европа через станцию Костанай-1.", "ru-RU-SvetlanaNeural"),
            ("您好！丝绸之路上的友谊。科斯塔奈是高效物流的关键枢纽！", "zh-CN-YunxiNeural"),
            ("Welcome to Kazakhstan transit network! Friction coefficient and steel rails guarantee ultra-fast delivery.", "en-US-BrianNeural"),
            ("Говорит Железнодорожный Рельс: держу нагрузку в тридцать тонн на ось, поезда КТЖ идут по графику!", "ru-RU-DmitryNeural")
        ]
    },
    {
        "out": "04_СПЕКТАКЛЬ_Сказка_Кощей_БабаЯга_Фотон.mp3",
        "lines": [
            ("Сказка на ночь на Радио-102. Кощей Бессмертный хвастается своей кибербезопасностью.", "ru-RU-SvetlanaNeural"),
            ("Моя смерть — в игле, игла в яйце, яйцо в утке, а утка зашифрована ключом SHA-256 в ядре A18!", "ru-RU-DmitryNeural"),
            ("А я, Баба-Яга, на ступе летаю по квантовым координатам! Ступа на автопилоте без бензина летает!", "ru-RU-SvetlanaNeural"),
            ("Quantum photon reporting: 300,000 kilometers per second, optical fibers online across Kazakhstan!", "en-US-BrianNeural")
        ]
    },
    {
        "out": "05_СПЕКТАКЛЬ_Дон_Кихот_и_Степной_Ветер.mp3",
        "lines": [
            ("Литературный перекресток Радио-102. Дон Кихот в степях Костаная.", "ru-RU-DmitryNeural"),
            ("¡Hola amigos! Veo gigantes en la estepa girando sus aspas. ¡No son gigantes, son molinos de viento modernos!", "es-ES-AlvaroNeural"),
            ("Дұрыс айтасың, рыцарь! Это наши костанайские ветроэлектростанции! Степной ветер вырабатывает чистые мегаватты энергии!", "kk-KZ-AigulNeural")
        ]
    },
    {
        "out": "06_СПЕКТАКЛЬ_Тазик_уполномочен_заявить.mp3",
        "lines": [
            ("Внимание! В эфире Радио-102 сатирический радиотеатр Тазик уполномочен заявить! Выпуск: Операция Скрытый резерв.", "ru-RU-SvetlanaNeural"),
            ("Сәлеметсіздер ме! Студияда Айгүл. Срочная новость из депо: ревизоры три недели искали потерянную цистерну с соляркой!", "kk-KZ-AigulNeural"),
            ("Қайырлы күн, әріптестер! Говорит машинист Дәулет из ТЧЭ-20. Да цистерна на третьем запасном пути стояла, её просто в бумажном журнале забыли отметить!", "kk-KZ-DauletNeural"),
            ("Коллеги, пока комиссия писала три тома объяснительных, датчики A18 по закрытому реестру за секунду сверили баланс и закрыли накладную. Пейте чай спокойно.", "ru-RU-DmitryNeural")
        ]
    }
]

# 2. ОДИНОЧНЫЕ ПЕРЕДАЧИ, РЕКЛАМА И НАУКА
SOLO_TRACKS = [
    ("07_НАУКА_Алдар_Иван_Молекула.mp3", "Шоу Веселая наука! Алдар-Көсе говорит: тепло идет от чая к баурсаку. Иван-Дурак добавляет: это второе начало термодинамики, локомотив без солярки не поедет! А Молекула ГСМ депо Мустанг толкает поршень в сорок атмосфер!", "ru-RU-DmitryNeural"),
    ("08_НАУКА_Шалтай_Ветер_Электрон.mp3", "Научный стендап на Радио-102! Шалтай-Болтай упал из-за гравитации, Степной Ветер объясняет аэродинамику, а Квантовый Электрон держит напряжение в контактной сети КТЖ!", "ru-RU-SvetlanaNeural"),
    ("09_ad_allur_autoplant.mp3", "Костанайский автозавод СарыаркаАвтоПром — локомотив отечественного машиностроения Казахстана. Надежность на каждом километре пути!", "ru-RU-DmitryNeural"),
    ("10_ad_mustang_depo.mp3", "Mustang Депо Костанай: прямой оптовый налив сертифицированного дизельного топлива для предприятий региона. Точный учет A18 Systems!", "ru-RU-DmitryNeural"),
    ("11_ad_melkombinat.mp3", "Костанайский Мелькомбинат — эталон качества мукомольной отрасли Казахстана. Экспортные поставки по всей Центральной Азии!", "kk-KZ-AigulNeural"),
    ("12_news_kostanay_morning.mp3", "Новости Костаная. Станция Костанай-1 и грузовой терминал работают в штатном режиме. График движения поездов соблюдается на сто процентов.", "ru-RU-DmitryNeural"),
    ("13_qazaqsha_tany_aigul.mp3", "Қайырлы таң, Қостанай! Радио-102 толқынында таңғы ақпараттық-сазды бағдарлама. Күніңіз сәтті өтсін!", "kk-KZ-AigulNeural"),
    ("14_gift_sergey_petrovich.mp3", "Персональный эфирный привет для Сергея Петровича Давыдова! Создателю системы AntiVavilon и Радио-102 — крепкого здоровья и нерушимой энергии!", "ru-RU-DmitryNeural")
]

async def build_all_audios():
    print("\n🎙 [A18 Master Rebuilder] Запуск озвучки всех спектаклей и программ...")
    
    # 1. Озвучка и склейка спектаклей
    for s_idx, spec in enumerate(SPECTACLES, 1):
        out_name = spec["out"]
        out_path = os.path.join(RADIO_DIR, out_name)
        print(f"\n🎭 [{s_idx}/{len(SPECTACLES)}] Запись спектакля: {out_name}")
        
        part_files = []
        for p_idx, (text, voice) in enumerate(spec["lines"]):
            part_file = os.path.join(TEMP_DIR, f"s_{s_idx}_{p_idx}.mp3")
            comm = edge_tts.Communicate(text, voice)
            await comm.save(part_file)
            if os.path.exists(part_file) and os.path.getsize(part_file) > 1000:
                part_files.append(part_file)
                print(f"  • Озвучено [{voice.split('-')[-1].replace('Neural','')}]: {os.path.getsize(part_file)} байт")
            else:
                print(f"  ❌ Ошибка генерации реплики {p_idx}")

        # Склейка через ffmpeg с нормализацией частоты
        if part_files:
            inputs = []
            for pf in part_files:
                inputs.extend(["-i", pf])
            filter_str = "".join([f"[{i}:a]" for i in range(len(part_files))])
            filter_str += f"concat=n={len(part_files)}:v=0:a=1[outa]"
            cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", filter_str, "-map", "[outa]", "-ar", "44100", "-ac", "2", "-b:a", "192k", out_path]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            size_kb = os.path.getsize(out_path) / 1024 if os.path.exists(out_path) else 0
            print(f"  ✅ Мастер спектакля готов: {out_name} ({size_kb:.1f} КБ)")

    # 2. Озвучка одиночных треков
    print(f"\n📢 Запись тематических программ и рекламы ({len(SOLO_TRACKS)} треков)...")
    for out_name, text, voice in SOLO_TRACKS:
        out_path = os.path.join(RADIO_DIR, out_name)
        comm = edge_tts.Communicate(text, voice)
        await comm.save(out_path)
        size_kb = os.path.getsize(out_path) / 1024 if os.path.exists(out_path) else 0
        print(f" • Записано: {out_name} ({size_kb:.1f} КБ)")

    print("\n🌟 Все передачи озвучены реальным звуком и готовы к эфиру!\n")

if __name__ == "__main__":
    asyncio.run(build_all_audios())
