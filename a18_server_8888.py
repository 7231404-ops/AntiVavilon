import json
from pathlib import Path
from aiohttp import web

REGISTRY_PATH = Path.home() / "AntiVavilon/registry.json"

async def handle_root(request):
    return web.Response(text="Радио контур Анти-Вавилон запущен!", content_type="text/plain", charset="utf-8")

async def handle_status(request):
    return web.json_response({"status": "AntiVavilon Autonomous Mesh Active"})

async def handle_registry(request):
    if REGISTRY_PATH.exists():
        with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return web.json_response(data)
    return web.json_response({"error": "Registry not found"}, status=404)

app = web.Application()
app.router.add_get("/", handle_root)
app.router.add_get("/status", handle_status)
app.router.add_get("/registry.json", handle_registry)

if __name__ == "__main__":
    web.run_app(app, host="127.0.0.1", port=8888)
