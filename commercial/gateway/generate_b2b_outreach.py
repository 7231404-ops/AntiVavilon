#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18 Systems — B2B Outreach Message Generator
Генерирует адресные питчи первого контакта по локальному реестру b2b_leads.csv
"""
import csv
import os
from datetime import datetime

LEADS_FILE = os.path.expanduser("~/AntiVavilon/data/b2b_leads.csv")
OUT_DIR = os.path.expanduser("~/AntiVavilon/docs/outreach")

TEMPLATES = {
    "fuel": (
        "Здравствуйте! Обращаюсь по направлению топливной логистики {company}.\n\n"
        "При междугородней доставке ГСМ ключевой риск — слепые зоны сотовой связи и задержка фиксации налива/слива. "
        "Мы разработали Edge-платформу A18 Systems (TRL 6, полигон депо ТЧ-20):\n"
        "• 100% On-Premise учет налива и уровня в емкостях без внешних облаков.\n"
        "• Локальный криптографический реестр SQLite: данные невозможно стереть задним числом.\n"
        "• Соответствие стандартам безопасности КВОИКИ и Закону РК о защите данных.\n\n"
        "Готовы развернуть автономный узел на 1 цистерне/резервуаре на 14 дней (Pilot Run). "
        "Готов направить паспорт пилота: @Davydov_SP (Сергей Петрович, Костанай)."
    ),
    "cold_chain": (
        "Здравствуйте! Вопрос по контролю температурного коридора {company}.\n\n"
        "На протяжённых степных маршрутах сбои рефрижераторов в зонах без GSM вскрываются только на пандусе приемки. "
        "A18 Systems решает это на уровне бортового автономного регистратора (TRL 6):\n"
        "• Непрерывный аудит t° и вибронагрузок в изолированном контуре внутри кузова.\n"
        "• Авто-формирование защищенного Акта рейса при въезде на терминал разгрузки.\n"
        "• Нулевая абонентская плата сторонним зарубежным SaaS.\n\n"
        "Предлагаем 14-дневный тестовый борт в параллель со штатными трекерами. "
        "Спецификация и паспорт решения: @Davydov_SP (Сергей Петрович, Костанай)."
    ),
    "industrial": (
        "Здравствуйте! Обращаюсь по вопросу мониторинга периметра и инфраструктуры {company}.\n\n"
        "При обрыве магистрального интернета стандартные облачные системы теряют реакцию на инциденты. "
        "A18 Systems — пограничный комплекс на ARMv8 (TRL 6, депо ТЧ-20):\n"
        "• Изолированный контур (Air-Gapped, локальные микросервисы runit).\n"
        "• Мгновенная фиксация нарушений периметра складов без задержек сетевого пинга.\n"
        "• Полная локализация данных внутри периметра предприятия (нормы КВОИКИ РК).\n\n"
        "Готовы провести экспресс-аудит участка и продемонстрировать автономный узел. "
        "Контакт: @Davydov_SP (Сергей Петрович, Костанай)."
    )
}

def detect_category(sector, pain_point):
    combined = f"{sector} {pain_point}".lower()
    if any(k in combined for k in ["fuel", "oil", "гсм", "нефть", "топлив"]):
        return "fuel"
    elif any(k in combined for k in ["cold", "холод", "мясо", "агро", "aitas", "refrig"]):
        return "cold_chain"
    else:
        return "industrial"

def build_outreach():
    if not os.path.exists(LEADS_FILE):
        print(f"[-] Файл {LEADS_FILE} не найден.")
        return

    os.makedirs(OUT_DIR, exist_ok=True)
    out_file = os.path.join(OUT_DIR, f"OUTREACH_QUEUE_{datetime.now().strftime('%Y%m%d')}.txt")

    count = 0
    with open(LEADS_FILE, "r", encoding="utf-8") as f, open(out_file, "w", encoding="utf-8") as out:
        reader = csv.reader(f)
        header = next(reader, None)
        out.write(f"# ОЧЕРЕДЬ B2B-ОТПРАВКИ A18 SYSTEMS — {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")

        for row in reader:
            if not row or len(row) < 5:
                continue
            ts, sector, pain, pilot, contact = row[0], row[1], row[2], row[3], row[4]
            cat = detect_category(sector, pain)
            msg = TEMPLATES[cat].format(company=sector.replace('_', ' '))

            out.write(f"=== КОНТРАГЕНТ: {sector} | КОНТАКТ: {contact} ===\n")
            out.write(f"Статус пилота: {pilot}\n")
            out.write(f"Текст сообщения:\n{msg}\n")
            out.write("-" * 60 + "\n\n")
            count += 1

    print(f"[+] Сформировано {count} адресных сообщений в файле:\n    {out_file}")

if __name__ == "__main__":
    build_outreach()
