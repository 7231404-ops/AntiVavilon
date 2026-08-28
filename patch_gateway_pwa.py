import os

gw_path = os.path.expanduser('~/AntiVavilon/a18_gateway.py')

with open(gw_path, 'r', encoding='utf-8') as f:
    code = f.read()

pwa_code = '''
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
'''

if "/app" not in code:
    code += "\n" + pwa_code
    with open(gw_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("[✓ GATEWAY PATCHED] WebApp PWA ручка /app и эндпоинт управления внедрены.")
