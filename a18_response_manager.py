import json
import os
import re
import datetime

FEEDBACK_FILE = os.path.expanduser("~/AntiVavilon/feedback_log.json")
GATEWAY_LOG = os.path.expanduser("~/AntiVavilon/wa_gateway/wa_gateway.log")
LEADS_FILE = os.path.expanduser("~/AntiVavilon/docs/leads/kazakhstan_b2b_leads.json")

def load_leads_map():
    leads_map = {}
    if os.path.exists(LEADS_FILE):
        try:
            with open(LEADS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    phone = str(item.get("phone", "")).strip().replace("+", "")
                    if phone:
                        leads_map[phone] = item.get("company", "B2B Клиент")
        except Exception:
            pass
    return leads_map

def classify_and_draft(text, company_name):
    text_lower = text.lower()
    if any(w in text_lower for w in ["цена", "стоимость", "прайс", "сколько", "тенге", "стоить"]):
        intent = "ЗАПРОС_ЦЕНЫ"
        draft = (
            f"Добрый день, {company_name}! Комплекс A18 Weight Control рассчитывается под весовую нагрузку и специфику узла:\n"
            "1. Промышленный модуль статического/динамического взвешивания с защитой от спуфинга.\n"
            "2. Прямая интеграция с 1С / ERP без сторонних облаков.\n"
            "Срок окупаемости на узлах отгрузки — от 1,5 до 3 месяцев за счет устранения расхождений в накладных. "
            "Подскажите, сколько весовых постов планируется к подключению?"
        )
    elif any(w in text_lower for w in ["подробнее", "что это", "презентация", "кп", "информация", "описание"]):
        intent = "ЗАПРОС_МАТЕРИАЛОВ"
        draft = (
            f"Здравствуйте, {company_name}! Система A18 осуществляет непрерывный телеметрический контроль массы, "
            "исключает несанкционированные корректировки данных и автоматически формирует защищенные реестры отгрузок.\n"
            "Материалы и кейсы доступны на нашей витрине: https://showcase.a18.systems\n"
            "Готовы провести экспресс-аудит текущего весового узла."
        )
    else:
        intent = "ОБЩИЙ_ДИАЛОГ"
        draft = f"Здравствуйте, {company_name}! Приняли ваш запрос по системе контроля веса A18. Специалист свяжется для уточнения технических деталей."
    return intent, draft

def check_gateway_and_feedback():
    leads_map = load_leads_map()
    incoming_events = []

    # Чтение лога шлюза с исключением системных сообщений
    if os.path.exists(GATEWAY_LOG):
        with open(GATEWAY_LOG, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if not line.strip().startswith("{"):
                    continue
                try:
                    obj = json.loads(line)
                    # Фильтруем служебный шум
                    if "msg" in obj and any(w in obj["msg"] for w in ["deprecated", "connected", "attempting", "QR"]):
                        continue
                    
                    # Проверяем наличие полезного сообщения от пользователя
                    msg_text = obj.get("text") or obj.get("message")
                    sender_jid = obj.get("from") or obj.get("sender")
                    
                    if msg_text and sender_jid:
                        phone = sender_jid.split("@")[0].replace("+", "")
                        comp_name = leads_map.get(phone, f"Контакт +{phone}")
                        incoming_events.append({
                            "source": "WhatsApp Шлюз",
                            "sender": comp_name,
                            "text": msg_text,
                            "timestamp": obj.get("time", str(datetime.datetime.now()))
                        })
                except Exception:
                    pass

    # Архивный фидбек (если есть новые обращения)
    if os.path.exists(FEEDBACK_FILE):
        try:
            with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
                fb = json.load(f)
                if isinstance(fb, list):
                    for item in fb:
                        if isinstance(item, dict) and "text" in item:
                            incoming_events.append({
                                "source": "FEEDBACK_LOG",
                                "sender": item.get("from", "Клиент"),
                                "text": item["text"],
                                "timestamp": item.get("timestamp", "-")
                            })
        except Exception:
            pass

    print(f"=== [A18 INCOMING RADAR] Актуальных входящих диалогов: {len(incoming_events)} ===")

    if not incoming_events:
        print("[INFO] Входящих клиентских запросов пока не зафиксировано. Шлюз на приёме.")
        return

    for ev in incoming_events:
        intent, draft = classify_and_draft(ev["text"], ev["sender"])
        print(f"\n[Источник: {ev['source']}] От: {ev['sender']} | Время: {ev['timestamp']}")
        print(f"Текст: \"{ev['text']}\"")
        print(f"-> Намерение: [{intent}]")
        print(f"-> Драфт КП:\n{draft}\n" + "-"*50)

if __name__ == "__main__":
    check_gateway_and_feedback()
