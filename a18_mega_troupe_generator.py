import asyncio
import os
import subprocess
import edge_tts

SHOWS = [
    # 1. Битва на кухне: Самовар, Чайник и Холодильник
    {
        "output": "01_СПЕКТАКЛЬ_Кухонный_совет_Самовар_Холодильник.mp3",
        "lines": [
            ("s1.mp3", "В эфире Радио-102 кухонный совет физиков! У микрофона Старый Самовар.", "ru-RU-DmitryNeural"),
            ("s2.mp3", "Guten Tag! Ich bin der Kühlschrank. Das zweite Gesetz der Thermodynamik besagt: Wärme fließt niemals von selbst von kalt zu warm!", "de-DE-ConradNeural"),
            ("s3.mp3", "Дұрыс айтасың, мұздатқыш! А я, Медный Чайник, говорю: пока пар под давлением кипит, чай остывать не собирается!", "kk-KZ-AigulNeural"),
            ("s4.mp3", "Вот так на простой кухне в Костанае мы и доказали закон сохранения энергии! Пейте чай и слушайте Радио-102!", "ru-RU-DmitryNeural")
        ]
    },
    # 2. Совет Трикстеров: Насреддин, Алдар-Көсе и Иван-Дурак
    {
        "output": "02_СПЕКТАКЛЬ_Совет_Трикстеров_Насреддин_Алдар_Иван.mp3",
        "lines": [
            ("t1.mp3", "Международный клуб трикстеров на Радио-102! Ходжа Насреддин на связи.", "ru-RU-SvetlanaNeural"),
            ("t2.mp3", "Merhaba dostlar! Akıl paradan üstündür. Sıfır artı sıfır eşittir bir, çünkü en büyük kazanç akıldır!", "tr-TR-AhmetNeural"),
            ("t3.mp3", "Бәрекелді, Қожанасыр! Алдар-Көсе де соны айтады: байдың алтынын емес, ақылын алған ұтады!", "kk-KZ-DauletNeural"),
            ("t4.mp3", "А я, Иван-Дурак, скажу проще: пока умники сорок семь дней спорили, печь на автопилоте сама в Костанай приехала!", "ru-RU-DmitryNeural")
        ]
    },
    # 3. Великий Шелковый Путь: Китайский Фарфор и Рельс КТЖ
    {
        "output": "03_СПЕКТАКЛЬ_Шелковый_Путь_Китайский_Чай_Рельс.mp3",
        "lines": [
            ("sh1.mp3", "Транзитный экспресс Радио-102. Коридор Китай – Европа через станцию Костанай-1.", "ru-RU-SvetlanaNeural"),
            ("sh2.mp3", "您好！丝绸之路上的友谊。科斯塔奈是高效物流的关键枢纽！", "zh-CN-YunxiNeural"),
            ("sh3.mp3", "Welcome to Kazakhstan transit network! Friction coefficient and steel rails guarantee ultra-fast delivery.", "en-US-BrianNeural"),
            ("sh4.mp3", "Говорит Железнодорожный Рельс: держу нагрузку в тридцать тонн на ось, поезда идут по графику!", "ru-RU-DmitryNeural")
        ]
    },
    # 4. Сказка о Цифровой Игле: Кощей, Баба-Яга и Фотон
    {
        "output": "04_СПЕКТАКЛЬ_Сказка_Кощей_БабаЯга_Фотон.mp3",
        "lines": [
            ("k1.mp3", "Сказка на ночь. Кощей Бессмертный хвастается своей кибербезопасностью.", "ru-RU-SvetlanaNeural"),
            ("k2.mp3", "Моя смерть — в игле, игла в яйце, яйцо в утке, а утка зашифрована ключом SHA-256 в ядре A18!", "ru-RU-DmitryNeural"),
            ("k3.mp3", "А я, Баба-Яга, на ступе летаю по квантовым координатам! Ступа на автопилоте без бензина летает!", "ru-RU-SvetlanaNeural"),
            ("k4.mp3", "Quantum photon reporting: 300,000 kilometers per second, optical fibers online across Kazakhstan!", "en-US-BrianNeural")
        ]
    },
    # 5. Дон Кихот и Костанайский Ветрогенератор
    {
        "output": "05_СПЕКТАКЛЬ_Дон_Кихот_и_Степной_Ветер.mp3",
        "lines": [
            ("d1.mp3", "Литературный перекресток Радио-102. Дон Кихот в степях Костаная.", "ru-RU-DmitryNeural"),
            ("d2.mp3", "¡Hola amigos! Veo gigantes en la estepa girando sus aspas. ¡No son gigantes, son molinos de viento modernos!", "es-ES-AlvaroNeural"),
            ("d3.mp3", "Дұрыс айтасың, рыцарь! Это наши костанайские ветроэлектростанции! Степной ветер вырабатывает чистые мегаватты энергии!", "kk-KZ-AigulNeural")
        ]
    },
    # 6. Научные Частушки и Степное Терме
    {
        "output": "06_СПЕКТАКЛЬ_Научные_Частушки_и_Степное_Терме.mp3",
        "lines": [
            ("ch1.mp3", "В эфире народный научный баттл: Скоморошьи частушки против степного терме!", "ru-RU-SvetlanaNeural"),
            ("ch2.mp3", "Эх, физика моя, квантовая штука! Закодировал ядро — кончилась докука!", "ru-RU-DmitryNeural"),
            ("ch3.mp3", "Домбыраның үнімен ғылымды жырлаймыз, А18 жүйесімен уақытты үнемдейміз!", "kk-KZ-DauletNeural")
        ]
    }
]

async def generate_mega_shows():
    temp_dir = "media/radio/mega_temp"
    os.makedirs(temp_dir, exist_ok=True)
    print("\n🎭 [A18 MEGA THEATRE] Генерация 6 интернациональных спектаклей...")
    
    for show in SHOWS:
        print(f"\n🎬 Сборка: {show['output']}...")
        part_files = []
        
        for fname, text, voice in show["lines"]:
            p = os.path.join(temp_dir, fname)
            comm = edge_tts.Communicate(text, voice)
            await comm.save(p)
            part_files.append(p)
            lang = voice.split('-')[0].upper()
            print(f" • [{lang}] {voice.split('-')[-1].replace('Neural','')}: «{text[:45]}...»")

        concat_list = os.path.join(temp_dir, "c.txt")
        with open(concat_list, "w", encoding="utf-8") as f:
            for pf in part_files:
                f.write(f"file '{os.path.abspath(pf)}'\n")

        out_track = os.path.abspath(os.path.join("media/radio", show["output"]))
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-c:a", "libmp3lame", "-b:a", "192k", out_track], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f" ✅ Готов мастер: {show['output']}")

    print("\n🌟 Все 6 мега-спектаклей труппы успешно созданы и готовы к вещанию!\n")

if __name__ == "__main__":
    asyncio.run(generate_mega_shows())
