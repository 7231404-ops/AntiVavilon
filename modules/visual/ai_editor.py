import os
import httpx

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

async def generate_radio_script(prompt_text: str, lang: str = "ru") -> str:
    if not GEMINI_API_KEY:
        return prompt_text  # Fallback если ключ не задан

    system_instruction = (
        "Ты — ведущий радиостанции 'Радио-102'. Напиши бодрый, профессиональный "
        "дикторский текст для радио-эфира без лишней 'воды'."
    )
    if lang == "kk":
        system_instruction += " Текст должен быть на казахском языке."

    payload = {
        "contents": [{"parts": [{"text": f"{system_instruction}\nТема: {prompt_text}"}]}]
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(GEMINI_URL, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                return data['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        print(f"[Visual AI Error] {e}")

    return prompt_text
