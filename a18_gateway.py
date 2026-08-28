import os
import subprocess
from fastapi import FastAPI
import uvicorn

app = FastAPI(title="A18 Control Gateway", version="1.0.0")

def check_process(name: str) -> str:
    res = os.system(f"pgrep -f {name} > /dev/null")
    return "ONLINE" if res == 0 else "OFFLINE"

@app.get("/api/v1/status")
def get_system_status():
    mem_free = subprocess.getoutput("df -h ~ | awk 'NR==2 {print $4}'")
    intros_dir = os.path.expanduser('~/AntiVavilon/media/radio/intros')
    intros_count = len(os.listdir(intros_dir)) if os.path.exists(intros_dir) else 0
    
    return {
        "status": "GREEN",
        "radio_engine": check_process("a18_radio_engine.py"),
        "bot_farm": check_process("bot_farm_engine.py"),
        "supervisor": check_process("supervisor.sh"),
        "memory_free": mem_free,
        "queued_intros": intros_count
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)


from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

web_dir = os.path.expanduser('~/AntiVavilon/web')
app.mount("/static", StaticFiles(directory=web_dir), name="static")

@app.get("/app")
async def read_pwa():
    return FileResponse(os.path.join(web_dir, 'index.html'))

@app.post("/api/v1/control")
async def control_api(action: str):
    if action == "skip":
        os.system("pkill -9 -f mpv")
        return {"status": "ok", "message": "Трек пропущен!"}
    elif action == "make_shorts":
        os.system("python3 ~/AntiVavilon/make_shorts.py &")
        return {"status": "ok", "message": "Рендеринг Shorts запущен!"}
    elif action == "gen_essay":
        os.system("python3 ~/AntiVavilon/ai_auto_philosopher.py &")
        return {"status": "ok", "message": "Генерация эссе запущена!"}
    return {"status": "error", "message": "Неизвестная команда"}
