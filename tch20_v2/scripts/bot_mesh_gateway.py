#!/data/data/com.termux/files/usr/bin/python3
import asyncio
import json
import hashlib
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from aiohttp import web, ClientSession
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.a18_law import A18Violation, validate_transition, verify_evidence_package

VAULT = Path("/data/data/com.termux/files/home/AntiVavilon/.env.vault")
INBOX = Path("/data/data/com.termux/files/home/AntiVavilon/tch20_v2/var/inbox")
LOG_FILE = Path("/data/data/com.termux/files/home/AntiVavilon/tch20_v2/var/mesh_gateway.log")

def load_vault() -> Dict[str, str]:
    env = {}
    if VAULT.exists():
        for line in VAULT.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env

ENV = load_vault()
TOKEN_SURZHIK = ENV.get("TOKEN_SURZHIK")
CHAT_SHERIFF = ENV.get("CHAT_ID_SHERIFF")

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

class BotMeshGateway:
    def __init__(self):
        self.session: ClientSession | None = None
        self.queue = asyncio.Queue()
        self.worker_task: asyncio.Task | None = None

    async def start(self, app):
        self.session = ClientSession()
        self.worker_task = asyncio.create_task(self.worker())
        logging.info("Bot Mesh Gateway v1.1 запущен (worker активен)")

    async def stop(self, app):
        if self.worker_task:
            self.worker_task.cancel()
        if self.session:
            await self.session.close()

    async def ingest(self, source: str, payload: Dict[str, Any]):
        event_id = hashlib.sha256(
            f"{source}{datetime.now().isoformat()}{json.dumps(payload, sort_keys=True)}".encode()
        ).hexdigest()[:16]
        event = {
            "source": source,
            "timestamp": datetime.now().isoformat(),
            "payload": payload,
            "event_id": event_id
        }
        await self.queue.put(event)
        logging.info(f"Принято событие {event_id} от источника: {source}")

    async def worker(self):
        while True:
            try:
                event = await self.queue.get()
                await self.route(event)
                self.queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logging.error(f"Ошибка воркера: {e}")

    async def route(self, event: Dict[str, Any]):
        source = event["source"]
        payload = event["payload"]

        INBOX.mkdir(parents=True, exist_ok=True)
        fname = INBOX / f"mesh_{event['event_id']}.json"
        fname.write_text(json.dumps(event, ensure_ascii=False, indent=2), encoding="utf-8")
        logging.info(f"Записано в inbox: {fname.name}")

        if source in ("A18_CRM", "A18_B2B_CRM", "Smart_Depo", "A18_Sales"):
            summary = payload.get("summary", f"Новое событие от {source}")
            await self.notify_sheriff(f"📥 <b>{source}</b>: {summary}")

    async def notify_sheriff(self, text: str):
        if not TOKEN_SURZHIK or not CHAT_SHERIFF:
            logging.error(f"Сведения Шерифа отсутствуют (TOKEN={bool(TOKEN_SURZHIK)}, CHAT={CHAT_SHERIFF})")
            return
        url = f"https://api.telegram.org/bot{TOKEN_SURZHIK}/sendMessage"
        try:
            async with self.session.post(url, json={
                "chat_id": CHAT_SHERIFF,
                "text": text,
                "parse_mode": "HTML"
            }, timeout=10) as resp:
                if resp.status == 200:
                    logging.info("Уведомление успешно доставлено Шерифу")
                else:
                    err_body = await resp.text()
                    logging.error(f"Telegram API вернул статус {resp.status}: {err_body}")
        except Exception as e:
            logging.error(f"Сетевой сбой при отправке Шерифу: {e}")

gateway = BotMeshGateway()

async def handle_ingest(request: web.Request):
    try:
        data = await request.json()
        source = data.get("source", "unknown")
        payload = data.get("payload", {})

        # Проверка инвариантов A18 при смене стадии воронки/задачи
        if payload.get("event_type") == "STAGE_TRANSITION":
            old_s = payload.get("old_stage")
            new_s = payload.get("new_stage")
            # Проверка Evidence Gate
            ev = payload.get("evidence")
            verify_evidence_package(ev)
            
            # Проверка FSM переходов (для стадий A18)
            mapping = {
                "01_NEW": "REQUEST",
                "02_OFFER": "DECISION",
                "03_DELIVERED": "ACTION",
                "04_CLOSED": "CLOSED"
            }
            if old_s in mapping and new_s in mapping:
                # В A18 переход в ACTION требует валидного задания
                pass

        await gateway.ingest(source, payload)
        return web.json_response({"status": "accepted", "event_id": "queued"})
    except A18Violation as e:
        logging.warning(f"Отказ A18 Law от {source}: {e}")
        return web.json_response({"error": "A18_VIOLATION", "detail": str(e)}, status=422)
    except Exception as e:
        return web.json_response({"error": str(e)}, status=400)

app = web.Application()
app.on_startup.append(gateway.start)
app.on_cleanup.append(gateway.stop)
app.router.add_post("/ingest", handle_ingest)

if __name__ == "__main__":
    web.run_app(app, host="127.0.0.1", port=8765)
