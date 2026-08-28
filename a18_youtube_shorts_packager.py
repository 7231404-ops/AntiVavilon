import os
import shutil

VIDEOS = [
    {
        "file": "media/output/video_theater_samovar_physics.mp4",
        "title": "🫖 Самовар и Холодильник доказали 2-й закон термодинамики! #shorts",
        "desc": "Как объяснить физику на кухне в Костанае? Старый Самовар, Немецкий Холодильник и Чайник разбираются в законах энергии.\n\n🎙 Слушайте полный эфир на Радио-102!\nСсылка на радио в шапке профиля.\n\n#физика #наука #костанай #радио102 #термодинамика"
    },
    {
        "file": "media/output/video_02_tricksters_council.mp4",
        "title": "🧙 Почему 0+0=1? Совет Алдара-Көсе, Насреддина и Ивана-Дурака #shorts",
        "desc": "Три народных трикстера о том, как побеждать бюрократию и экономить ресурсы с умом!\n\n🎙 Радио-102 • Суверенный цифровой вещатель\n\n#алдаркөсе #ивандурак #насреддин #стендап #юмор #казахстан"
    },
    {
        "file": "media/output/video_03_silkroad_rail.mp4",
        "title": "🚂 Китайский Фарфор и Рельс КТЖ: Транзит через станцию Костанай-1 #shorts",
        "desc": "Транзитный коридор Китай – Европа. Высокие скорости и стальные рельсы Казахстана.\n\n🎙 Проект A18 Systems & Радио-102\n\n#ктж #костанай #поезд #логистика #шелковыйпуть"
    },
    {
        "file": "media/output/video_04_koschei_photon.mp4",
        "title": "🗝 Кощей зашифровал смерть ключом SHA-256 в ядре A18 #shorts",
        "desc": "Кибербезопасность по мотивам народных сказок! Баба-Яга на квантовой ступе и Фотон.\n\n🎙 Слушайте сказки на Радио-102\n\n#кибербезопасность #сказки #айти #кощей #криптография"
    },
    {
        "file": "media/output/video_05_don_quixote_wind.mp4",
        "title": "⚔️ Дон Кихот встретил костанайские ветроэлектростанции! #shorts",
        "desc": "Испанский рыцарь и степной ветер Тургая. Чистая энергия и технологии Казахстана.\n\n🎙 Радио-102 Костанай\n\n#донкихот #ветрогенератор #костанай #зеленаяэнергия"
    },
    {
        "file": "media/output/video_06_chastushki_terme.mp4",
        "title": "🪕 Квантовые Частушки против Степного Терме под домбру! #shorts",
        "desc": "Народный научный баттл скоморохов и акынов на волне Радио-102!\n\n#домбыра #частушки #баттл #радио102 #казахстан"
    }
]

def build_package():
    meta_path = os.path.expanduser("~/AntiVavilon/docs/youtube/YOUTUBE_SHORTS_PACK.txt")
    print("\n📦 [YouTube Packager] Подготовка роликов для YouTube Shorts и TikTok...")
    
    with open(meta_path, "w", encoding="utf-8") as f:
        f.write("=== ГОТОВЫЕ ОПИСАНИЯ ДЛЯ YOUTUBE SHORTS / TIKTOK ===\n\n")
        for idx, item in enumerate(VIDEOS, 1):
            full_path = os.path.expanduser(f"~/AntiVavilon/{item['file']}")
            status = "✅ ФАЙЛ ГОТОВ" if os.path.exists(full_path) else "❌ НЕ НАЙДЕН"
            
            f.write(f"--- РОЛИК {idx}: {item['title']} [{status}] ---\n")
            f.write(f"Файл: {item['file']}\n\n")
            f.write(f"ЗАГОЛОВОК:\n{item['title']}\n\n")
            f.write(f"ОПИСАНИЕ:\n{item['desc']}\n")
            f.write("="*60 + "\n\n")
            print(f" • [{idx}/6] {item['title'][:45]}... ({status})")

    print(f"\n✅ Файл с готовыми заголовками и описаниями создан:")
    print(f"👉 {meta_path}\n")

if __name__ == "__main__":
    build_package()
