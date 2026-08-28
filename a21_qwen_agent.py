import requests
import json
import os
import a18_outreach_engine

# Локальный эндпоинт Qwen 3.8 27B (llama-server / Atomic Chat)
QWEN_ENDPOINT = "http://127.0.0.1:8080/v1/chat/completions"
WA_GATEWAY_URL = "http://127.0.0.1:3000/send"

SYSTEM_PROMPT = """Ты — ведущий инженер и архитектор суверенной операционной системы AntiVavilon OS.
Твоя задача: профессионально, емко и аргументированно отвечать на входящие сообщения клиентов из Казахстана (B2B: промышленность, логистика, ритейл, КТЖ).
Правила:
1. 100% On-Premise, защита от скруток, логирование SHA-256, интеграция с 1С через REST/ODBC без изменения домена Windows.
2. Отвечай кратко, уважительно, по делу (3-5 предложений), завершай призывом к 15-минутному созвону или пилоту на 3 дня.
3. Без воды и канцеляризмов."""

def generate_qwen_response(client_text, company_name="Клиент", profile="B2B"):
    payload = {
        "model": "qwen3.8-27b",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Компания: {company_name}\nПрофиль: {profile}\nВходящее сообщение: \"{client_text}\"\nСформируй встречный ответ для WhatsApp:"}
        ],
        "temperature": 0.3,
        "max_tokens": 300
    }
    
    try:
        res = requests.post(QWEN_ENDPOINT, json=payload, timeout=30)
        if res.status_code == 200:
            return res.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"⚠️ Локальный Qwen недоступен ({e}), переключаюсь на резервный сценарий...")
    
    return "Добрый день! Предлагаем развернуть пилотный узел на 3 дня в изолированном контуре без риска для вашей инфраструктуры. В какой день удобно обсудить детали?"

def handle_incoming_message(phone, text, company_name="Партнер"):
    print(f"\n🧠 [QWEN 27B] Обработка входящего от {phone}: {text}")
    
    # 1. Генерация ответа через нейросеть
    ai_reply = generate_qwen_response(text, company_name=company_name)
    print(f"💬 Сгенерированный ответ:\n{ai_reply}")
    
    # 2. Отправка через локальный Headless-шлюз WhatsApp
    try:
        res = requests.post(WA_GATEWAY_URL, json={"phone": phone, "message": ai_reply}, timeout=10)
        if res.status_code == 200:
            print("🚀 Ответ успешно доставлен клиенту в WhatsApp!")
            a18_outreach_engine.mark_as_answered(company_name, f"Qwen auto-reply: {text[:30]}")
    except Exception as e:
        print(f"❌ Ошибка отправки через шлюз: {e}")

if __name__ == "__main__":
    # Тестовый прогон
    test_text = "У нас уже стоит 1С и Windows Server, зачем нам ваш софт?"
    handle_incoming_message("77142391004", test_text, "ТОО «СарыаркаАвтоПром»")
