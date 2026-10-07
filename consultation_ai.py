#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
from datetime import datetime

DB = "consultations.db"

conn = sqlite3.connect(DB)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS consultations(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    client_name TEXT,
    request TEXT,
    belief TEXT,
    motivation INTEGER,
    risk INTEGER,
    notes TEXT
)
""")

conn.commit()

answers = {}

questions = [
    "Имя клиента",
    "Основной запрос",
    "Почему обратился сейчас",
    "Как проявляется проблема",
    "Что думает о себе",
    "Желаемый результат"
]

print("=" * 60)
print("DIAGNOSTIC AI")
print("=" * 60)

for q in questions:
    answers[q] = input(f"{q}: ").strip()

while True:
    try:
        motivation = int(
            input("Готовность (1-10): ")
        )

        if 1 <= motivation <= 10:
            break

    except ValueError:
        pass

belief_text = answers[
    "Что думает о себе"
].lower()

beliefs = {
    "Я дурак": [
        "дурак",
        "тупой",
        "глупый",
        "отстал"
    ],
    "Я слабый": [
        "слабак",
        "слабый"
    ],
    "Я никому не нужен": [
        "нет друзей",
        "одинок",
        "никому не нужен"
    ],
    "Я неудачник": [
        "неудачник",
        "лузер"
    ]
}

main_belief = "Не определено"

best_score = 0

for belief, words in beliefs.items():

    score = 0

    for word in words:
        if word in belief_text:
            score += 1

    if score > best_score:
        best_score = score
        main_belief = belief

risk_words = [
    "сдохнуть",
    "умереть",
    "не хочу жить",
    "суицид",
    "надоело жить"
]

combined = " ".join(
    v.lower()
    for v in answers.values()
)

risk = 0

for word in risk_words:
    if word in combined:
        risk = 1
        break

print("\n" + "=" * 60)
print("АНАЛИЗ")
print("=" * 60)

print("Клиент:",
      answers["Имя клиента"])

print("Гипотеза:",
      main_belief)

print("Мотивация:",
      motivation)

if risk:
    print("⚠ Риск кризиса обнаружен")
else:
    print("✅ Явных кризисных маркеров нет")

if main_belief == "Я дурак":
    print(
        "\nСледующий вопрос:"
    )
    print(
        "Когда впервые решили, что вы дурак?"
    )

elif main_belief == "Я слабый":
    print(
        "\nСледующий вопрос:"
    )
    print(
        "Когда впервые почувствовали себя слабым?"
    )

elif main_belief == "Я никому не нужен":
    print(
        "\nСледующий вопрос:"
    )
    print(
        "Когда впервые почувствовали себя одиноким?"
    )

notes = input(
    "\nЗаметки консультанта: "
)

cur.execute(
    """
    INSERT INTO consultations(
        date,
        client_name,
        request,
        belief,
        motivation,
        risk,
        notes
    )
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
    (
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        answers["Имя клиента"],
        answers["Основной запрос"],
        main_belief,
        motivation,
        risk,
        notes
    )
)

conn.commit()

print("\n=== СТАТИСТИКА ===")

total = cur.execute(
    "SELECT COUNT(*) FROM consultations"
).fetchone()[0]

print(
    "Всего консультаций:",
    total
)

conn.close()

print(
    "\n✅ Сохранено в consultations.db"
)

