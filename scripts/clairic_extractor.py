#!/usr/bin/env python3
import os
import sys
import json
import re
import urllib.request
import urllib.error

BASE_DIR = os.path.expanduser("~/AntiVavilon")
ACC_FILE = os.path.join(BASE_DIR, "data/cf_account_id.txt")
TOK_FILE = os.path.join(BASE_DIR, "data/cf_api_token.txt")

def fallback_data(text):
    return {
        "title": "Специальное предложение",
        "subtitle": text[:100] if text else "Индивидуальные условия сотрудничества",
        "price": "По запросу",
        "bullets": [
            "Прямое согласование требований",
            "Быстрый запуск и адаптация",
            "Гарантия результата"
        ],
        "contact": "@a18_support"
    }

def extract_offer_data(raw_text):
    if not os.path.exists(ACC_FILE) or not os.path.exists(TOK_FILE):
        return fallback_data(raw_text)

    with open(ACC_FILE, "r", encoding="utf-8") as f:
        account_id = f.read().strip()
    with open(TOK_FILE, "r", encoding="utf-8") as f:
        token = f.read().strip()

    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/qwen/qwen3.8-27b"

    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a strict data extractor for a website builder. "
                    "Extract entities from user input and output ONLY a valid JSON object with keys: "
                    "title (string, short punchy product name), "
                    "subtitle (string, one concise value proposition sentence), "
                    "price (string, clear price with currency), "
                    "bullets (array of strings, 3-5 concrete benefits), "
                    "contact (string, phone, handle or email). "
                    "Do not include markdown fences, comments, or intro text."
                )
            },
            {
                "role": "user",
                "content": raw_text
            }
        ]
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if not data.get("success"):
                return fallback_data(raw_text)

            res = data.get("result", {})
            if "response" in res and isinstance(res["response"], dict):
                return res["response"]

            choices = res.get("choices", [])
            if choices and "message" in choices[0]:
                content = choices[0]["message"].get("content", "").strip()
                clean_json = re.sub(r"^```(?:json)?|```$", "", content, flags=re.MULTILINE).strip()
                # Поиск первого валидного блока JSON
                match = re.search(r"\{.*\}", clean_json, re.DOTALL)
                if match:
                    parsed = json.loads(match.group(0))
                    if isinstance(parsed, dict) and "title" in parsed:
                        return parsed
    except Exception as e:
        sys.stderr.write(f"[WARN] Ошибка извлечения AI: {e}\n")

    return fallback_data(raw_text)

if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else ""
    result = extract_offer_data(text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
