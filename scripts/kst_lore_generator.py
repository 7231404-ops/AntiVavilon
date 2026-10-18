#!/usr/bin/env python3
import json
import random
from pathlib import Path
from datetime import datetime

BASE_DIR = Path('/data/data/com.termux/files/home/AntiVavilon')
MEM_DIR = BASE_DIR / 'memory_of_kostanay'
STORIES_DIR = MEM_DIR / 'db' / 'stories'
LORE_DIR = MEM_DIR / 'lore'
LORE_FILE = MEM_DIR / 'lore_memory.json'
ENCOUNTERS_FILE = MEM_DIR / 'encounters_ledger.json'

ARCHETYPES = {
    "Ё": {
        "canonical_name": "Буква Ё",
        "aliases": ["буква ё", "ё", "диакритика", "литера"],
        "voice": "ru-RU-SvetlanaNeural", "pitch": "+20Hz", "rate": "+15%",
        "esp_pitch": "85", "esp_speed": "170",
        "rivals": ["ИЕРОГЛИФ", "НОЛЬ"],
        "allies": ["ДИСКРИМИНАНТ"],
        "arb_weight": 0.8,
        "arbitration_line": "Типографский надзор требует уважения к точкам! Прекратить фонетический хаос на улицах Костаная!",
        "lexicon": ["типографский саботаж", "две точки над головой", "диакритический бунт", "литерный оттиск"]
    },
    "ИЕРОГЛИФ": {
        "canonical_name": "Иероглиф 永",
        "aliases": ["иероглиф", "вечность", "永", "тушь"],
        "voice": "ru-RU-DmitryNeural", "pitch": "-25Hz", "rate": "-20%",
        "esp_pitch": "20", "esp_speed": "100",
        "rivals": ["Ё", "ОМ"],
        "allies": ["НОЛЬ"],
        "arb_weight": 1.2,
        "arbitration_line": "Тобол течет сквозь века, смывая суету. Пусть спор затихнет в восьми чертах вечности.",
        "lexicon": ["течение Тобола", "тушь на сыром шелке", "восемь вечных черт", "неподвижное созерцание"]
    },
    "ТАЗ": {
        "canonical_name": "Оцинкованный Таз",
        "aliases": ["таз", "оцинкованный", "таз уполномочен заявить", "цинк"],
        "voice": "ru-RU-DmitryNeural", "pitch": "-5Hz", "rate": "+0%",
        "esp_pitch": "45", "esp_speed": "140",
        "rivals": ["ЭЛЕКТРОН"],
        "allies": ["ОМ"],
        "arb_weight": 2.0,
        "arbitration_line": "Акустический надзор Костаная требует тишины! Цинк вибрирует от ваших споров! Внести инцидент в реестр без права апелляции!",
        "lexicon": ["цинковое дно", "протокол заводской столовой", "акустический резонанс", "стандарт ГОСТ"]
    },
    "ОМ": {
        "canonical_name": "Закон Ома",
        "aliases": ["закон ома", "ом", "сопротивление", "напряжение"],
        "voice": "ru-RU-DmitryNeural", "pitch": "-15Hz", "rate": "+5%",
        "esp_pitch": "30", "esp_speed": "130",
        "rivals": ["ЭЛЕКТРОН"],
        "allies": ["ДИСКРИМИНАНТ", "ТАЗ"],
        "arb_weight": 1.0,
        "arbitration_line": "Сила тока пропорциональна спокойствию! Разомкнуть цепь конфликта немедленно!",
        "lexicon": ["падение напряжения", "сопротивление среды", "разность потенциалов", "неумолимый расчет"]
    },
    "ЭЛЕКТРОН": {
        "canonical_name": "Электрон (e⁻)",
        "aliases": ["электрон", "скиталец", "козел отпущения", "заряд"],
        "voice": "ru-RU-SvetlanaNeural", "pitch": "+30Hz", "rate": "+25%",
        "esp_pitch": "95", "esp_speed": "190",
        "rivals": ["ОМ", "ТАЗ"],
        "allies": ["Ё"],
        "arb_weight": 0.4,
        "arbitration_line": "Хватит нагнетать потенциал! Я сейчас уйду на корпус и оставлю вас без освещения!",
        "lexicon": ["пробитая фаза", "квантовый скачок", "пробой изоляции", "утечка на влажный корпус"]
    },
    "ДИСКРИМИНАНТ": {
        "canonical_name": "Дискриминант (D)",
        "aliases": ["дискриминант", "детерминант", "парабола", "корни"],
        "voice": "ru-RU-DmitryNeural", "pitch": "-10Hz", "rate": "+0%",
        "esp_pitch": "40", "esp_speed": "135",
        "rivals": ["НОЛЬ"],
        "allies": ["ОМ", "Ё"],
        "arb_weight": 1.1,
        "arbitration_line": "D меньше нуля! Действительных корней для спора нет. Заседание закрыто!",
        "lexicon": ["b в квадрате минус 4ac", "два вещественных корня", "строгий детерминизм", "сечение параболы"]
    },
    "НОЛЬ": {
        "canonical_name": "Абсолютный Ноль",
        "aliases": ["ноль", "нуль", "пустота", "поглощение"],
        "voice": "ru-RU-DmitryNeural", "pitch": "-30Hz", "rate": "-15%",
        "esp_pitch": "15", "esp_speed": "110",
        "rivals": ["ДИСКРИМИНАНТ"],
        "allies": ["ИЕРОГЛИФ"],
        "arb_weight": 2.5,
        "arbitration_line": "Умножаю любые претензии на ноль. В архиве восстанавливается абсолютное равновесие.",
        "lexicon": ["начало координат", "абсолютная пустота", "поглощение любого множителя", "нейтралитет"]
    }
}

LOCATIONS = [
    "Перекресток Абая — Тарана",
    "Набережная 25-летия Независимости у Тобола",
    "Трансформаторная подстанция в промзоне КСК",
    "Типографский тупик на улице Мауленова",
    "Центральный сквер возле Главпочтамта"
]

def map_to_archetype_key(raw_name):
    low = raw_name.lower()
    for arch_key, data in ARCHETYPES.items():
        for alias in data["aliases"]:
            if alias in low:
                return arch_key
    return "ТАЗ"

def build_identity_table():
    table = {}
    if LORE_DIR.exists():
        for f in LORE_DIR.glob("*.json"):
            try:
                data = json.load(open(f, encoding='utf-8'))
                c_id = data.get("id") or f.stem
                raw_name = data.get("name") or data.get("title") or c_id
                arch_key = map_to_archetype_key(raw_name)
                table[c_id] = {
                    "raw_name": raw_name,
                    "archetype_key": arch_key,
                    "canonical_name": ARCHETYPES[arch_key]["canonical_name"],
                    "profile": ARCHETYPES[arch_key]
                }
            except Exception:
                pass
    return table

def get_pair_key(arch_a, arch_b):
    return "<->".join(sorted([arch_a, arch_b]))

def load_encounters():
    if ENCOUNTERS_FILE.exists():
        try:
            with open(ENCOUNTERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def update_encounters(arch_a, arch_b, story_id):
    ledger = load_encounters()
    key = get_pair_key(arch_a, arch_b)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    entry = ledger.get(key, {
        "encounters": 0,
        "first_seen": now_str,
        "last_seen": now_str,
        "history": []
    })

    entry["encounters"] += 1
    entry["last_seen"] = now_str
    entry["last_story_id"] = story_id
    if story_id not in entry["history"]:
        entry["history"].append(story_id)

    # Уровень напряжённости по количеству встреч
    c = entry["encounters"]
    if c == 1:
        entry["tension"] = "ПЕРВЫЙ КОНТАКТ"
    elif c <= 3:
        entry["tension"] = "СИТУАТИВНОЕ СТОЛКНОВЕНИЕ"
    else:
        entry["tension"] = "ХРОНИЧЕСКАЯ ВРАЖДА"

    ledger[key] = entry
    with open(ENCOUNTERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(ledger, f, ensure_ascii=False, indent=2)

    return entry

def select_weighted_opponent(arch_a, available_ids, identities):
    rival_keys = set(ARCHETYPES[arch_a].get("rivals", []))
    rival_pool = []
    neutral_pool = []

    for c_id in available_ids:
        c_arch = identities.get(c_id, {}).get("archetype_key") or map_to_archetype_key(c_id)
        if c_arch == arch_a:
            continue
        if c_arch in rival_keys:
            rival_pool.append(c_id)
        else:
            neutral_pool.append(c_id)

    if rival_pool and (random.random() < 0.75 or not neutral_pool):
        return random.choice(rival_pool)
    elif neutral_pool:
        return random.choice(neutral_pool)
    elif rival_pool:
        return random.choice(rival_pool)
    return None

def select_weighted_arbiter(arch_a, arch_b):
    pool = [k for k in ARCHETYPES.keys() if k != arch_a and k != arch_b]
    weights = [ARCHETYPES[k].get("arb_weight", 1.0) for k in pool]
    return random.choices(pool, weights=weights, k=1)[0]

def generate_story_with_memory():
    if not LORE_FILE.exists():
        print("[-] Файл lore_memory.json не найден.")
        return

    identities = build_identity_table()
    with open(LORE_FILE, 'r', encoding='utf-8') as f:
        memory = json.load(f)

    all_ids = list(memory.keys())
    if len(all_ids) < 2:
        print("[-] Недостаточно сущностей в памяти.")
        return

    # Выбор участников
    candidates = [c for c in all_ids if memory[c].get("past_clashes")]
    id_a = random.choice(candidates if candidates else all_ids)
    info_a = identities.get(id_a, {
        "raw_name": id_a, "archetype_key": map_to_archetype_key(id_a),
        "canonical_name": ARCHETYPES[map_to_archetype_key(id_a)]["canonical_name"],
        "profile": ARCHETYPES[map_to_archetype_key(id_a)]
    })
    arch_a = info_a["archetype_key"]

    available_others = [c for c in all_ids if c != id_a]
    id_b = select_weighted_opponent(arch_a, available_others, identities)
    if not id_b:
        print("[-] Не удалось подобрать оппонента.")
        return

    info_b = identities.get(id_b, {
        "raw_name": id_b, "archetype_key": map_to_archetype_key(id_b),
        "canonical_name": ARCHETYPES[map_to_archetype_key(id_b)]["canonical_name"],
        "profile": ARCHETYPES[map_to_archetype_key(id_b)]
    })
    arch_b = info_b["archetype_key"]

    arbiter_key = select_weighted_arbiter(arch_a, arch_b)
    arbiter_info = ARCHETYPES[arbiter_key]

    name_a = info_a["canonical_name"]
    name_b = info_b["canonical_name"]
    arbiter_name = arbiter_info["canonical_name"]

    prof_a = info_a["profile"]
    prof_b = info_b["profile"]

    # Идентификатор нового артефакта
    next_num = len(list(STORIES_DIR.glob("kst-lore-*.json"))) + 1
    story_id = f"kst-lore-{next_num:06d}"

    # Фиксация в динамическом леджере отношений
    enc_data = update_encounters(arch_a, arch_b, story_id)
    enc_count = enc_data["encounters"]
    tension = enc_data["tension"]

    # Преемственность по архивам памяти
    past_clashes = memory[id_a].get("past_clashes", [])
    if past_clashes:
        ref_clash = random.choice(past_clashes)
        clash_title = ref_clash.split(":", 1)[-1].strip() if ":" in ref_clash else ref_clash
    else:
        clash_title = "Дело об архивном молчании"

    loc = random.choice(LOCATIONS)
    title = f"Коллизия на {loc.split('/')[0].strip()}: {name_a} против {name_b}"

    lex_a = random.choice(prof_a["lexicon"])
    lex_b = random.choice(prof_b["lexicon"])

    # Драматургическая адаптация реплики под историю встреч
    if enc_count == 1:
        opening = f"Стой на месте! Это наш первый открытый протокол, но дело «{clash_title}» уже бросает тень на город!"
    elif enc_count <= 3:
        opening = f"Снова ты! Наш счет вырос до {enc_count} столкновений! Дело «{clash_title}» еще не закрыто, а ты снова искажаешь баланс!"
    else:
        opening = f"Это уже {enc_count}-я стычка! Наша хроника переросла в открытую войну! Ты продолжаешь сеять смуту, используя {lex_a} прямо здесь, где {loc}!"

    lines = [
        {
            "speaker": name_a,
            "text": f"{opening} Прекрати призывать {lex_a}!"
        },
        {
            "speaker": name_b,
            "text": f"Твоя память считает встречи, но не понимает сути. В тот раз архивы устояли. Сейчас в силу вступает {lex_b}, и старые расчеты бессильны перед Тоболом."
        },
        {
            "speaker": arbiter_name,
            "text": arbiter_info["arbitration_line"]
        },
        {
            "speaker": name_a,
            "text": f"{arbiter_name} прав. Мы вносим {enc_count}-ю запись в реестр узла. Но в следующий раз {lex_a} не оставит тебе шанса ускользнуть!"
        }
    ]

    story_card = {
        "id": story_id,
        "title": title,
        "characters": [name_a, name_b, arbiter_name],
        "archetypes": [arch_a, arch_b, arbiter_key],
        "social_graph": {
            "pair": get_pair_key(arch_a, arch_b),
            "encounter_number": enc_count,
            "tension_level": tension,
            "origin_clash": clash_title,
            "location": loc
        },
        "lifecycle": {
            "status": "approved",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "queued_at": None
        },
        "audio": {
            "master_file": f"/data/data/com.termux/files/home/AntiVavilon/memory_of_kostanay/audio/master/{story_id}.mp3",
            "master_sha256": None,
            "duration_sec": 0.0
        },
        "script": lines
    }

    out_json = STORIES_DIR / f"{story_id}.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(story_card, f, ensure_ascii=False, indent=2)

    print("==================================================================")
    print("        АНТИВАВИЛОН // ДИНАМИЧЕСКИЙ ОНТОЛОГИЧЕСКИЙ ДВИЖОК         ")
    print("==================================================================")
    print(f"Сформирован артефакт : {story_id}")
    print(f"Заголовок           : {title}")
    print(f"Пара архетипов      : {arch_a} <--> {arch_b}")
    print(f"Счётчик встреч      : #{enc_count} [{tension}]")
    print(f"Весовой арбитр      : {arbiter_name} [{arbiter_key}] (вес {arbiter_info['arb_weight']})")
    print(f"Отсылка к истории   : «{clash_title}»")
    print(f"Локация             : {loc}")
    print("------------------------------------------------------------------")
    print("Фрагмент диалога:")
    print(f"  [{lines[0]['speaker']}]: {lines[0]['text']}")
    print(f"  [{lines[1]['speaker']}]: {lines[1]['text']}")
    print(f"  [{lines[2]['speaker']}]: {lines[2]['text']}")
    print("------------------------------------------------------------------")
    print(f"[OK] Карточка сохранена со статусом approved: {out_json.name}")
    print("==================================================================")

if __name__ == "__main__":
    generate_story_with_memory()
