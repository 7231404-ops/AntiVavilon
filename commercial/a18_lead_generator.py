import os
import json

TARGETS = [
    {
        "company": "ТОО «СарыаркаАвтоПром»",
        "contact_person": "Отдел снабжения / ИТ-дирекция",
        "offer_type": "CRM_MESSENGER",
        "message": "Здравствуйте! A18 Systems (Костанай). Предлагаем подключить прямой ИИ-шлюз WhatsApp/Telegram к вашей учетной системе для ускорения обработки входящих заявок и техдокументации. Тестовый период 14 дней. Подробнее: sergey@a18.systems"
    },
    {
        "company": "ТОО «Костанайский Мелькомбинат»",
        "contact_person": "Логистика / Сбыт",
        "offer_type": "LOGISTICS_AUDIT",
        "message": "Здравствуйте! Автоматизируем документооборот и контроль списания ГСМ для агропредприятий Костанайской области на базе A18 Systems. Готовы предоставить демо-стенд. Контакты: sergey@a18.systems"
    },
    {
        "company": "ТЧЭ-20 (Костанайское отделение КТЖ)",
        "contact_person": "Руководство депо / Ревизорский аппарат",
        "offer_type": "KTZ_ORACLE_PILOT",
        "message": "Уважаемые коллеги! Во исполнение ППРК №370 предлагаем пилотное внедрение A18 Sovereign Oracle для проверки регламентов ТО-1 (Приказ №540-ЦЗ) с 0% риском ошибок. Официальное письмо готово к передаче в канцелярию."
    }
]

def generate_leads_pack():
    os.makedirs("docs/leads", exist_ok=True)
    out_path = "docs/leads/kostanay_b2b_leads.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(TARGETS, f, ensure_ascii=False, indent=2)

    print("\n=======================================================")
    print("🎯 B2B ЛИД-КОНТУР A18 SYSTEMS (КОСТАНАЙ)")
    print("=======================================================\n")
    for idx, t in enumerate(TARGETS, 1):
        print(f"[{idx}] {t['company']} ({t['contact_person']})")
        print(f"💬 Текст для WhatsApp/Email:\n«{t['message']}»\n")
    print(f"✅ База лидов сохранена: {out_path}\n")

if __name__ == "__main__":
    generate_leads_pack()
