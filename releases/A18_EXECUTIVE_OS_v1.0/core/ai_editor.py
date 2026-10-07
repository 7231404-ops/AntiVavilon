import asyncio
import os
import re
import httpx
from dotenv import load_dotenv

load_dotenv()

MODELS = ["gemini-2.0-flash", "gemini-2.0-flash-lite"]

async def enhance_text_for_radio(text: str, lang: str = "ru") -> str:
    raw_keys = os.getenv("GEMINI_API_KEY", "")
    api_keys = [k.strip().strip("'\"").strip() for k in raw_keys.split(",") if k.strip()]

    if not api_keys:
        return text

    system_instruction = "Ты — диктор радио 'Тюбитейка FM'. Перепиши текст для эфира с иронией, драйвом и юмором."
    if lang == "kk":
        system_instruction = "Сен 'Тюбитейка FM' радио жүргізушісісің. Мәтінді радио форматына сай өңде."

    prompt = f"{system_instruction}\nИсходный текст: {text}"

    async with httpx.AsyncClient(timeout=5.0) as client:
        for api_key in api_keys:
            for model in MODELS:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                payload = {"contents": [{"parts": [{"text": prompt}]}]}

                try:
                    response = await client.post(url, json=payload)
                    if response.status_code == 200:
                        data = response.json()
                        try:
                            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
                        except (KeyError, IndexError):
                            pass
                    elif response.status_code == 429:
                        print(f"⚠️ Лимит 429 ({model}), используем оригинал или след. модель")
                        await asyncio.sleep(1)
                    else:
                        break
                except Exception:
                    break

    return text
