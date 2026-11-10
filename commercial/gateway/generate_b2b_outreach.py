#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18 Systems — B2B Outreach Message Generator
Генерирует целевые питчи первого контакта по чистым промышленным контрагентам РК
"""
import csv
import os
from datetime import datetime

LEADS_FILE = os.path.expanduser("~/AntiVavilon/data/b2b_leads.csv")
OUT_DIR = os.path.expanduser("~/AntiVavilon/docs/outreach")

TEMPLATES = {
    "fuel": (
        "Здравствуйте! Обращаюсь по направлению топливной логистики и учета {company}.\n\n"
        "При транспортировке ГСМ по междугородним маршрутам ключевой риск — слепые зоны сотовой связи и задержка фиксации налива/слива. "
        "Мы разработали пограничную Edge-платформу A18 Systems (TRL 6, подтверждено на полигоне депо ТЧ-20 ст. Костанай):\n"
        "• 100% On-Premise учет налива и уровня в емкостях без внешних серверов.\n"
        "• Локальный криптографический реестр SQLite: данные невозможно исказить задним числом.\n"
        "• Строгое соответствие требованиям КВОИКИ и Закону РК «О персональных данных» (трансграничная передача исключена).\n\n"
        "Готовы развернуть автономный узел на 1 контрольной цистерне или резервуаре на 14 дней (Pilot Run). "
        "Готов направить технологический паспорт решения: @Davydov_SP (Сергей Петрович, системный разработчик, Костанай)."
    ),
    "cold_chain": (
        "Здравствуйте! Вопрос по контролю температурного коридора автопарка {company}.\n\n"
        "На протяжённых степных трассах Казахстана сбои климатических установок в зонах без GSM вскрываются только на пандусе приемки. "
        "A18 Systems решает эту задачу на уровне бортового автономного регистратора (TRL 6):\n"
        "• Непрерывный аудит t° и вибронагрузок в изолированном контуре внутри кузова.\n"
        "• Авто-формирование защищенного Акта рейса при въезде на терминал разгрузки (подтверждение целостности холодовой цепи для сетей).\n"
        "• Нулевая абонентская плата сторонним зарубежным облачным сервисам.\n\n"
        "Предлагаем 14-дневный тестовый борт в параллель со штатными трекерами для сравнения детализации инцидентов. "
        "Спецификация и паспорт решения: @Davydov_SP (Сергей Петрович, Костанай)."
    ),
    "industrial": (
        "Здравствуйте! Обращаюсь по вопросу мониторинга периметра и технологической инфраструктуры {company}.\n\n"
        "При обрыве магистрального интернета стандартные облачные системы теряют реакцию на инциденты. "
        "A18 Systems — пограничный комплекс на ARMv8 под управлением супервизора runit (TRL 6, депо ТЧ-20 ст. Костанай):\n"
        "• Изолированный контур (Air-Gapped, локальные микросервисы).\n"
        "• Мгновенная фиксация нарушений периметра и целостности складов без задержек сетевого пинга.\n"
        "• Полная локализация данных внутри периметра предприятия (нормы КВОИКИ РК).\n\n"
        "Готовы провести экспресс-аудит участка и продемонстрировать автономный узел в действии. "
        "Контакт для связи: @Davydov_SP (Сергей Петрович, Костанай)."
    )
}

def detect_category(sector, pain_point):
    combined = f"{sector} {pain_point}".lower()
    if any(k in combined for k in ["fuel", "oil", "гсм", "нефть", "топлив", "налив"]):
        return "fuel"
    elif any(k in combined for k in ["cold", "холод", "термо", "мясо", "aitas"]):
        return "cold_chain"
    else:
        return "industrial"

def build_outreach():
    if not os.path.exists(LEADS_FILE):
        print(f"[-] Файл {LEADS_FILE} не найден.")
        return

    os.makedirs(OUT_DIR, exist_ok=True)
    out_file = os.path.join(OUT_DIR, "OUTREACH_QUEUE_CLEAN.txt")

    count = 0
    with open(LEADS_FILE, "r", encoding="utf-8") as f, open(out_file, "w", encoding="utf-8") as out:
        reader = csv.reader(f)
        header = next(reader, None)
        out.write(f"# ЦЕЛЕВАЯ ОЧЕРЕДЬ B2B-ОТПРАВКИ A18 SYSTEMS — {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")

        for row in reader:
            if not row or len(row) < 6:
                continue
            ts, sector, pain, pilot, contact, status = row[0], row[1], row[2], row[3], row[4], row[5]
            
            # Пропускаем референсный полигон
            if status == "REFERENCE_SITE":
                continue

            company_clean = sector.replace("_", " ")
            cat = detect_category(sector, pain)
            msg = TEMPLATES[cat].format(company=company_clean)

            out.write(f"=== ПРЕДПРИЯТИЕ: {sector} ===\n")
            out.write(f"Контакт/Ссылка: {contact}\n")
            out.write(f"Специфика задачи: {pain}\n")
            out.write(f"Формат пилота: {pilot}\n")
            out.write(f"Текст сообщения:\n{msg}\n")
            out.write("-" * 60 + "\n\n")
            count += 1

    print(f"[+] Сформировано {count} целевых сообщений в файле:\n    {out_file}")

if __name__ == "__main__":
    build_outreach()
