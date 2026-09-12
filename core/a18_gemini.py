#!/usr/bin/env python3

import os
import requests
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(
    BASE_DIR / ".env.dispatcher"
)


API_KEY = os.getenv("GEMINI_API_KEY")

MODEL = "gemini-flash-latest"

URL = (
    "https://generativelanguage.googleapis.com/"
    f"v1beta/models/{MODEL}:generateContent"
)


if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY missing in .env.dispatcher"
    )


def ask(prompt: str, timeout: int = 60):

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    }


    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    }


    response = requests.post(
        URL,
        headers=headers,
        json=payload,
        timeout=timeout
    )


    if response.status_code != 200:
        raise RuntimeError(
            f"Gemini API error {response.status_code}: "
            f"{response.text}"
        )


    data = response.json()


    return (
        data["candidates"][0]
        ["content"]["parts"][0]["text"]
    )


def analyze(text: str):

    return ask(
        f"""
Ты аналитический модуль A18.SYSTEMS.

Проанализируй данные:

{text}

Дай:
1. Ключевые факты
2. Риски
3. Возможные действия
4. Рекомендации руководителю
"""
    )


def generate_report(context: str):

    return ask(
        f"""
Ты формируешь управленческий отчёт A18.SYSTEMS.

Контекст:

{context}

Создай структурированный отчёт:
- Состояние
- Отклонения
- Причины
- Решения
- Следующие шаги
"""
    )


if __name__ == "__main__":

    print("=== A18 GEMINI CORE TEST ===")

    result = ask(
        "Объясни роль AI в промышленной аналитике в двух предложениях."
    )

    print(result)
