import sqlite3, subprocess, time, os, random
from pathlib import Path
from datetime import datetime

BASE = Path.home() / "AntiVavilon"
DB = BASE / "radio.db"
RUN = BASE / "run"
LOG = BASE / "logs" / "radio_engine.log"
RUN.mkdir(parents=True, exist_ok=True)
(BASE / "logs").mkdir(parents=True, exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(line+"\n")
    try:
        c=sqlite3.connect(DB); c.execute("INSERT INTO live_logs(event_type,message,timestamp) VALUES (?,?,?)",("ENGINE_V2",msg,ts)); c.commit(); c.close()
    except: pass

def get_duration(p):
    try:
        out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(p)],text=True).strip()
        return float(out)
    except: return 40.0

def play(p):
    log(f"PLAY > {p.name}")
    subprocess.run(["termux-media-player","play",str(p)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_tracks_by_cat():
    conn=sqlite3.connect(DB); cur=conn.cursor()
    rows=cur.execute("SELECT file_path, track_title FROM playlist_tracks").fetchall(); conn.close()
    cats={"podcast":[],"standup":[],"news":[],"jingle":[],"time":[],"other":[]}
    for fp,title in rows:
        p=Path(fp)
        if not p.is_absolute(): p=BASE/p
        if not p.exists(): 
            log(f"MISSING {p}"); continue
        low=str(p).lower()+title.lower()
        if "news" in low or "новость" in low: cats["news"].append((p,title))
        elif "standup" in low or "стендап" in low: cats["standup"].append((p,title))
        elif "podcast" in low or "подкаст" in low or "тюбитейка" in low: cats["podcast"].append((p,title))
        elif "jingle" in low or "джингл" in low: cats["jingle"].append((p,title))
        elif "time" in low or "время" in low: cats["time"].append((p,title))
        else: cats["other"].append((p,title))
    return cats

def speak_time():
    now=datetime.now()
    # Генерим время на лету через TTS, если нет файла
    text=f"Костанай, {now.hour} часов {now.minute} минут. Радио 102 Тюбитейка."
    log(f"TALK TIME: {text}")
    try: subprocess.run(["termux-tts-speak",text], timeout=10)
    except: pass

if __name__=="__main__":
    log("=== RADIO-102 V2 HOT CLOCK START ===")
    cats=get_tracks_by_cat()
    log(f"CATS: news={len(cats['news'])} standup={len(cats['standup'])} podcast={len(cats['podcast'])} other={len(cats['other'])}")
    if not any(cats.values()):
        log("FATAL: нет треков"); exit(1)

    last_hour=-1
    last_half=-1
    
    while True:
        now=datetime.now()
        minute=now.minute
        hour=now.hour

        # --- ТОП ЧАСА :00 - обязательный ---
        if now.minute==0 and hour!=last_hour:
            last_hour=hour
            log(f"--- CLOCK TOP HOUR {hour:02d}:00 ---")
            speak_time()
            time.sleep(2)
            if cats["news"]:
                p,t=random.choice(cats["news"]); play(p); time.sleep(get_duration(p)+0.8)
            continue

        # --- ПОЛУЧАС :30 ---
        if now.minute==30 and hour*2+1 != last_half:
            last_half=hour*2+1
            log(f"--- CLOCK HALF {hour:02d}:30 ---")
            speak_time()
            time.sleep(1.5)
            continue

        # --- :15 и :45 - джингл + время ---
        if now.minute in (15,45) and now.second<5:
            log(f"--- CLOCK QUARTER {hour:02d}:{minute:02d} ---")
            speak_time()
            time.sleep(1)
            # не зацикливаем, даем пройти
            time.sleep(55)
            continue

        # --- ОБЫЧНАЯ РОТАЦИЯ ПО ПРАВИЛУ, А НЕ ШАФФЛ ВСЕГО ---
        # Утро 6-10: новости важнее
        if 6 <= hour < 10:
            pool=[]
            if minute < 20: pool=cats["news"]+cats["podcast"]
            else: pool=cats["standup"]+cats["podcast"]+cats["other"]
        else:
            pool=cats["podcast"]+cats["standup"]+cats["news"]+cats["other"]

        if not pool: pool=cats["other"]
        if not pool: time.sleep(5); continue

        p,t=random.choice(pool)
        play(p)
        dur=get_duration(p)
        log(f"NOW: {t} | {dur:.1f}s | {p.name}")
        time.sleep(max(1.0, dur+0.8))
