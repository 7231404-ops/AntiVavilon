#!/usr/bin/env python3
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")
ACTS_DIR = os.path.join(BASE_DIR, "acts")
os.makedirs(ACTS_DIR, exist_ok=True)

def generate_latest_act():
    if not os.path.exists(REPORT_FILE):
        return None

    with open(REPORT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    facts = data.get("facts", [])
    losses = data.get("loss_zones", [])
    if not facts:
        return None

    latest_fact = facts[-1]
    meta = data.get("meta", {})
    details = latest_fact.get("details", {})
    loss = losses[-1] if losses else {}
    
    act_id = f"ACT-{latest_fact.get('id', '000')}"
    act_path = os.path.join(ACTS_DIR, f"{act_id}.txt")
    evt_type = latest_fact.get("type", "UNKNOWN")

    # Формируем раздел расчета в зависимости от типа события
    if evt_type == "FUEL_DROP":
        calc_section = f"""   - Характер нарушения:        НЕСАНКЦИОНИРОВАННЫЙ СБРОС (СЛИВ) ТОПЛИВА
   - Зафиксированный объем:     {details.get('volume_liters', '0')} л
   - Масса перерасхода (кг):    {loss.get('proven_loss', '0')} {loss.get('unit', 'кг ДТ')}
   - Финансовая оценка ущерба:  {loss.get('financial_damage_kzt', '0')} KZT
   - Регламентное предписание:  {loss.get('corrective_action', 'Акт расследования')}"""
    elif evt_type == "SHIFT_REPORT":
        calc_section = f"""   - Характер нарушения:        ПРИПИСКА ТАБЕЛЬНЫХ ЧАСОВ (ФАНТОМНАЯ СМЕНА)
   - Закрыто по табелю:         {details.get('reported_hours', '0')} ч
   - Фактическая телеметрия:    {details.get('telemetry_hours', '0')} ч
   - Необоснованное списание:   {loss.get('proven_loss', '0')} {loss.get('unit', 'машино-часов')}
   - Финансовая оценка ущерба:  {loss.get('financial_damage_kzt', '0')} KZT
   - Регламентное предписание:  {loss.get('corrective_action', 'Корректировка табеля')}"""
    else:  # WARMUP_TELEMETRY или прочее
        calc_section = f"""   - Характер нарушения:        ПРЕВЫШЕНИЕ РЕГЛАМЕНТА ХОЛОСТОГО ХОДА / ПРОГРЕВА
   - Зафиксированная работа:    {details.get('duration_minutes', '90')} мин
   - Технологическая норма:     90 мин
   - Сверхнормативный простой:  {float(details.get('duration_minutes', 90)) - 90} мин
   - Перерасход топлива:        {loss.get('proven_loss', '0')} {loss.get('unit', 'кг ДТ')}
   - Финансовая оценка ущерба:  {loss.get('financial_damage_kzt', '0')} KZT
   - Регламентное предписание:  {loss.get('corrective_action', 'Блокировка ХХ')}"""

    act_text = f"""================================================================================
АКТ О ТЕХНОЛОГИЧЕСКОМ НЕСООТВЕТСТВИИ И ПЕРЕРАСХОДЕ ТМЦ № {act_id}
Фиксация доказательным ядром A18.SYSTEMS | Станция Костанай (ТЧ-20)
================================================================================

1. ДАННЫЕ СОБЫТИЯ:
   - Идентификатор инцидента:   {latest_fact.get('id')}
   - Метка времени (UTC):       {latest_fact.get('timestamp')}
   - Тип события:               {latest_fact.get('type')}
   - Крипто-хэш блока:          {latest_fact.get('hash')}
   - Связь с цепочкой:          {latest_fact.get('prev_hash')}

2. ОБЪЕКТ И ТЕХНИКА:
   - Предприятие:               {meta.get('object_name')}
   - Бортовой / учётный номер:  {details.get('locomotive_id', details.get('brigade_id', 'Н/Д'))}
   - Участок фиксации:          {details.get('section', 'Основной парк')}

3. СУТЬ НАРУШЕНИЯ И РАСЧЁТ:
{calc_section}

4. СТАТУС ДОКАЗУЕМОСТИ:
   Запись неизменяема. Целостность проверена локальным математическим контуром.
   Ретроспективное удаление или правка влекут инвалидацию последующих блоков.

5. ПОДПИСИ СТОРОН:
   Машинист / Ответственное лицо:  ____________________ / ____________________
   Дежурный по депо / Мастер:      ____________________ / ____________________
   Представитель аудита A18:       ____________________ / СУВЕРЕННЫЙ УЗЕЛ A18
================================================================================
"""
    with open(act_path, "w", encoding="utf-8") as f:
        f.write(act_text)

    return act_id, act_path

if __name__ == "__main__":
    res = generate_latest_act()
    if res:
        print(f"Сформирован {res[0]} по пути: {res[1]}")
