import asyncio
import aiohttp
import logging

BOT_TOKENS = {
    "A18_SYSTEMS_bot": "YOUR_MAIN_BOT_TOKEN",
    "AntiVavilon Control": "TOKEN_AV_NODE1",
    "A18 Sales Bot": "TOKEN_A18_SALES",
}

MAIN_BOT_TOKEN = BOT_TOKENS["A18_SYSTEMS_bot"]
TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/{method}"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

async def check_bot_status(session: aiohttp.ClientSession, name: str, token: str) -> dict:
    url = TELEGRAM_API_URL.format(token=token, method="getWebhookInfo")
    try:
        async with session.get(url, timeout=5) as response:
            if response.status == 200:
                data = await response.json()
                result = data.get("result", {})
                return {
                    "bot": name,
                    "status": "ONLINE",
                    "url": result.get("url", "Polling/None"),
                    "pending_updates": result.get("pending_update_count", 0),
                    "last_error": result.get("last_error_message", None)
                }
            return {"bot": name, "status": "ERROR", "code": response.status}
    except Exception as e:
        return {"bot": name, "status": "OFFLINE", "error": str(e)}

async def run_audit():
    async with aiohttp.ClientSession() as session:
        tasks = [check_bot_status(session, name, token) for name, token in BOT_TOKENS.items()]
        results = await asyncio.gather(*tasks)

        online_count = sum(1 for r in results if r["status"] == "ONLINE")
        logging.info(f"Аудит завершен. Онлайн: {online_count}/{len(BOT_TOKENS)}")
        print(results)
        return results

if __name__ == "__main__":
    asyncio.run(run_audit())
