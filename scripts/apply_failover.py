import re

agent_path = "/data/data/com.termux/files/home/AntiVavilon/a18_sovereign_agent.py"
with open(agent_path, "r", encoding="utf-8") as f:
    code = f.read()

# Обновляем call_gemini на перебор моделей при 503/429
new_call_gemini = """def call_gemini(client_id: str, new_message: str) -> str:
    key = load_gemini_key()
    history = get_history_text(client_id)
    full_prompt = (
        f"{SYSTEM_PROMPT}\\n\\n"
        f"История диалога:\\n{history}\\n\\n"
        f"Новое сообщение клиента: {new_message}\\n"
        f"Консультант:"
    )
    
    models = ["gemini-3.6-flash", "gemini-2.5-pro", "gemini-2.5-flash"]
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {"temperature": 0.3}
    }

    for m in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=12)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            else:
                print(f"[Gemini Failover] Модель {m} ответила статусом {r.status_code}")
        except Exception as e:
            print(f"[Gemini Failover] Ошибка на {m}: {e}")

    # Умный fallback в зависимости от текста клиента
    msg_l = new_message.lower()
    if any(w in msg_l for w in ["85", "50", "соглас", "реквизит", "запуска", "чек"]):
        return (
            "Принято! Фиксируем комплект развертывания ТЧ-20. "
            "Реквизиты для оплаты (Kaspi): +7 701 531 99 90. Срок запуска — до конца недели. "
            "После перевода направьте подтверждение/чек в этот чат."
        )
    return (
        "Здравствуйте! По контуру ТЧ-20 доступны два формата:\\n"
        "1. Тестовый пилот (14 дней) — 50 000 KZT\\n"
        "2. Полный комплекс развертывания — 85 000 KZT\\n\\n"
        "Включает узел телеметрии, регламенты ТУ-1/ТУ-152 и Executive Summary v5.6. "
        "Срок запуска — до конца текущей недели. Какой вариант фиксируем?"
    )"""

code = re.sub(r'def call_gemini\(client_id: str, new_message: str\) -> str:.*?(?=def process_client_query)', new_call_gemini + "\n\n", code, flags=re.DOTALL)

with open(agent_path, "w", encoding="utf-8") as f:
    f.write(code)

print("✅ Патч Failover успешно применен к a18_sovereign_agent.py")
