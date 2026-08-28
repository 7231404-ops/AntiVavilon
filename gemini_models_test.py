#!/usr/bin/env python3

import os
import json
import requests
from dotenv import load_dotenv


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(
    os.path.join(BASE_DIR, ".env.dispatcher")
)


API_KEY = os.getenv("GEMINI_API_KEY")


if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY отсутствует в .env.dispatcher"
    )


URL = (
    "https://generativelanguage.googleapis.com/"
    "v1beta/models"
)


def get_models():

    response = requests.get(
        URL,
        params={
            "key": API_KEY
        },
        timeout=30
    )

    print("HTTP STATUS:", response.status_code)

    if response.status_code != 200:
        print(response.text)
        return

    data = response.json()

    print()
    print("=== AVAILABLE GEMINI MODELS ===")

    for model in data.get("models", []):

        print(
            "\nMODEL:",
            model.get("name")
        )

        print(
            "METHODS:",
            model.get(
                "supportedGenerationMethods"
            )
        )


if __name__ == "__main__":

    print("=== A18 GEMINI MODEL DISCOVERY ===")

    get_models()
