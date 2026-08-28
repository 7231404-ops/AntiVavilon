import sqlite3
from datetime import datetime

DB = "data/mustang_depot.db"
OUT = "A18_PRODUCT/A18_EXECUTIVE_REPORT_AUTO.md"

conn = sqlite3.connect(DB)
cur = conn.cursor()


def count(table):
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    return cur.fetchone()[0]


# =========================
# Метрики
# =========================

clients = count("clients")
deals = count("deals")
enterprises = count("enterprises")
pipeline = count("pipeline")

cur.execute("SELECT SUM(amount) FROM deals")
amount = cur.fetchone()[0] or 0


# =========================
# Предприятия
# =========================

cur.execute("""
SELECT name, type, city, status
FROM enterprises
ORDER BY id
""")

enterprise_rows = cur.fetchall()

enterprise_text = ""

for name, sector, city, status in enterprise_rows:
    enterprise_text += (
        f"- {name} | {sector} | {city} | {status}\n"
    )


# =========================
# Сделки
# =========================

cur.execute("""
SELECT
    deals.name,
    clients.name,
    deals.amount,
    deals.date,
    deals.stage
FROM deals
LEFT JOIN clients
ON deals.client_id = clients.id
ORDER BY deals.id
""")

deal_text = ""

for deal_name, client_name, deal_amount, date, stage in cur.fetchall():

    if client_name is None:
        client_name = "Не указан"

    deal_text += (
        f"- Клиент: {client_name} | "
        f"Сделка: {deal_name} | "
        f"{deal_amount:,.0f} | "
        f"{date} | {stage}\n"
    )


# =========================
# Recommendations
# =========================

recommendations = []

cur.execute("""
SELECT COUNT(*)
FROM enterprises
WHERE status LIKE '%Холодный%'
""")

cold_count = cur.fetchone()[0]

if cold_count:
    recommendations.append(
        f"Холодные контакты требуют внимания: {cold_count}"
    )


cur.execute("""
SELECT COUNT(*)
FROM enterprises
WHERE status LIKE '%потенциала%'
""")

potential_count = cur.fetchone()[0]

if potential_count:
    recommendations.append(
        f"Есть объекты с потенциалом: {potential_count}"
    )


recommendations.append(
    f"Pipeline содержит объектов: {pipeline}"
)


recommendation_text = "\n".join(
    "- " + x for x in recommendations
)


# =========================
# Decision Engine
# =========================

priorities = []

cur.execute("""
SELECT name, status
FROM enterprises
WHERE status LIKE '%ЛПР%'
""")

for name, status in cur.fetchall():
    priorities.append(
        f"ВЫСОКИЙ: {name} | {status} | персональный контакт"
    )


cur.execute("""
SELECT name, status
FROM enterprises
WHERE status LIKE '%потенциала%'
""")

for name, status in cur.fetchall():
    priorities.append(
        f"СРЕДНИЙ: {name} | {status} | диагностика"
    )


priority_text = "\n".join(
    "- " + x for x in priorities
)


# =========================
# Risk Engine
# =========================

risks = []

if cold_count:
    risks.append(
        f"Есть {cold_count} холодных контакта без активного действия"
    )

if pipeline:
    risks.append(
        "Pipeline требует регулярного контроля движения"
    )

risks.append(
    "Часть объектов требует уточнения следующих шагов"
)

risk_text = "\n".join(
    "- " + x for x in risks
)


# =========================
# Opportunity Engine
# =========================

opportunities = []

if pipeline:
    opportunities.append(
        f"{pipeline} объектов имеют потенциал развития"
    )

if potential_count:
    opportunities.append(
        f"{potential_count} предприятия готовы к дополнительной диагностике"
    )

if amount:
    opportunities.append(
        "Есть подтверждённый коммерческий результат"
    )

opportunity_text = "\n".join(
    "- " + x for x in opportunities
)


# =========================
# Отчёт
# =========================

report = f"""# A18 SYSTEMS
## Automated Executive Intelligence Report

Источник:
Mustang Core / A18 Operational Database

Дата:
{datetime.now().strftime('%d.%m.%Y')}

---

# 1. Состояние контура

Предприятия: {enterprises}

Клиенты: {clients}

Сделки: {deals}

Pipeline: {pipeline}

Закрытая сумма:
{amount:,.0f}

---

# 2. Карта предприятий

{enterprise_text}

---

# 3. Коммерческий контур

{deal_text}

---

# 4. Recommendations Engine

{recommendation_text}

---

# 5. Decision Engine

{priority_text}

---

# 6. Risk Engine

{risk_text}

---

# 7. Opportunity Engine

{opportunity_text}

---

# 8. Следующий уровень

A18 готов к развитию:

- прогнозированию;
- автоматическим отчётам;
- контролю изменений;
- поддержке управленческих решений.

---

A18 SYSTEMS

От данных — к решениям.
"""


with open(OUT, "w", encoding="utf-8") as file:
    file.write(report)


conn.close()

print("A18 REPORT GENERATED:", OUT)

