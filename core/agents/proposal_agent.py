import json
import os
import sys

AUDIT_PATH = "data/market_validation/process_audits.json"

def generate_proposal(audit_id):
    if not os.path.exists(AUDIT_PATH):
        print("❌ База аудитов не найдена!")
        return

    with open(AUDIT_PATH, "r", encoding="utf-8") as f:
        audits = json.load(f)

    audit = next((a for a in audits if str(a.get("id")) == str(audit_id)), None)
    if not audit:
        print(f"❌ Аудит с ID {audit_id} не найден!")
        return

    company = audit.get("company", "Клиент")
    contact = audit.get("contact", "Представитель")
    process_name = audit.get("process_name", "Бизнес-процесс")
    bottleneck = audit.get("bottleneck", "Ручные операции")
    expected_change = audit.get("expected-change") or audit.get("expected_change", "Повышение эффективности")

    proposal = f"""
======================================================================
💼 КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ / ТЗ: АВТОМАТИЗАЦИЯ ПРОЦЕССА
======================================================================
📌 Кому: {company} ({contact})
📌 Проект: Автоматизация модуля «{process_name}»
----------------------------------------------------------------------

1. 🎯 ТЕКУЩАЯ ПРОБЛЕМА И УЗКОЕ МЕСТО:
   • Фиксируемый барьер: {bottleneck}
   • Риски: задержки передачи данных, человеческий фактор, отсутствие прозрачности.

2. 🚀 ПРЕДЛАГАЕМОЕ РЕШЕНИЕ (A18 OS Architecture):
   • Развертывание локального агента учета и маршрутизации заявок.
   • Интеграция с Telegram-интерфейсом для ответственных сотрудников.
   • Автоматический фиксирующий тайм-штамп на каждом этапе обработки.
   • Прозрачная история статусов и авто-уведомления о задержках.

3. 📈 ОЖИДАЕМЫЙ ЭФФЕКТ:
   • {expected_change}
   • Полный контроль над временем обработки 24/7.

4. ⏱️ СРОКИ И ЭТАПЫ ВНЕДРЕНИЯ:
   • Этап 1: Настройка локального контура и бот-интерфейса (1-2 дня).
   • Этап 2: Тестирование на реальном потоке заявок (1 день).
   • Этап 3: Передача автономного узла клиенту.

======================================================================
💡 Предложение сформировано автоматически агентом A18 Proposal Engine.
======================================================================
"""

    output_dir = "data/proposals"
    os.makedirs(output_dir, exist_ok=True)
    file_path = f"{output_dir}/proposal_{company.replace(' ', '_').replace('\"', '')}_{audit_id}.txt"
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(proposal)

    print(f"✅ [PROPOSAL AGENT] Готовое КП сгенерировано и сохранено!")
    print(f"📄 Файл: {file_path}\n")
    print(proposal)

if __name__ == "__main__":
    audit_id = sys.argv[1] if len(sys.argv) > 1 else "5"
    generate_proposal(audit_id)
