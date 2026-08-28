import asyncio
import os
import httpx
from dotenv import load_dotenv
import core.local_ai as local_ai

load_dotenv()

MODELS = ["gemini-2.0-flash", "gemini-2.0-flash-lite"]

async def enhance_text_for_radio(text: str, lang: str = "ru") -> str:
    raw_keys = os.getenv("GEMINI_API_KEY", "")
    api_keys = [k.strip().strip("'\"").strip() for k in raw_keys.split(",") if k.strip()]

    # 1. Попытка через облачный Gemini API (если есть ключ)
    if api_keys:
        system_instruction = "Ты — диктор радио 'Тюбитейка FM'. Перепиши текст для эфира в 1-2 предложения с иронией, драйвом и юмором."
        if lang == "kk":
            system_instruction = "Сен 'Тюбитейка FM' радио жүргізушісісің. 1-2 сөйлеммен қысқа әрі көңілді эфирлік мәтін жаз."

        prompt = f"{system_instruction}\nИсходный текст: {text}"

        async with httpx.AsyncClient(timeout=4.0) as client:
            for api_key in api_keys:
                for model in MODELS:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                    payload = {"contents": [{"parts": [{"text": prompt}]}]}

                    try:
                        response = await client.post(url, json=payload)
                        if response.status_code == 200:
                            data = response.json()
                            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
                    except Exception:
                        break

    # 2. Мгновенный фолбэк на локальный автономный Qwen 1.5B (llama.cpp)
    print("🔄 Переключение на локальный автономный ИИ (llama.cpp)...")
    local_result = await local_ai.generate_offline_radio_text(text, lang)
    
    # Очистка служебных маркеров
    cleaned = local_result.replace("[end of text]", "").strip()
    return cleaned if cleaned else text
