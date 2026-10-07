#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from datetime import datetime

answers = {}

QUESTIONS = [
    "Имя клиента",
    "Основной запрос",
    "Почему обратился сейчас",
    "Как проявляется проблема",
    "Когда возникает",
    "Последствия проблемы",
    "Что думает о себе",
    "Как влияет на отношения",
    "Как влияет на работу/деньги",
    "Как влияет на здоровье",
    "Что уже пробовал",
    "Почему не получилось решить",
    "Желаемый результат",
    "Что даст этот результат",
    "Почему это важно",
    "Что будет если ничего не менять"
]

print("=" * 70)
print("ДИАГНОСТИЧЕСКАЯ КОНСУЛЬТАЦИЯ")
print("=" * 70)

for q in QUESTIONS:
    answers[q] = input(f"\n{q}: ").strip()

while True:
    try:
        score = int(input("\nГотовность к изменениям (1-10): "))
        if 1 <= score <= 10:
            answers["Готовность"] = score
            break
        print("Введите число от 1 до 10.")
    except ValueError:
        print("Введите число от 1 до 10.")

answers["Предложенное решение"] = input(
    "\nПредложенное решение: "
).strip()

answers["Следующий шаг"] = input(
    "\nСледующий шаг: "
).strip()

client_text = " ".join(
    str(v).lower()
    for v in answers.values()
)

belief_patterns = {
    "Я дурак": [
        "дурак",
        "тупой",
        "глупый",
        "отстал"
    ],

    "Я слабый": [
        "слабак",
        "слабый",
        "не справлюсь"
    ],

    "Я неудачник": [
        "неудачник",
        "лузер",
        "ничего хорошего"
    ],

    "Я никому не нужен": [
        "нет друзей",
        "одинок",
        "никому не нужен"
    ],

    "Со мной что-то не так": [
        "сломанный",
        "ненормальный",
        "со мной что-то не так"
    ]
}

matched_beliefs = []

for belief, words in belief_patterns.items():

    count = 0

    for word in words:
        if word in client_text:
            count += 1

    if count:
        matched_beliefs.append(
            (belief, count)
        )

matched_beliefs.sort(
    key=lambda x: x[1],
    reverse=True
)

danger_words = [
    "надоело жить",
    "не хочу жить",
    "сдохнуть",
    "умереть",
    "охота сдохнуть",
    "суицид",
    "убить себя",
    "покончить с собой"
]

risk_detected = any(
    word in client_text
    for word in danger_words
)

print("\n")
print("=" * 70)
print("РЕЗУЛЬТАТ АНАЛИЗА")
print("=" * 70)

print(f"\nКлиент: {answers['Имя клиента']}")
print(f"Запрос: {answers['Основной запрос']}")
print(f"Цель: {answers['Желаемый результат']}")
print(f"Готовность: {answers['Готовность']}/10")

if answers["Готовность"] >= 8:
    print("Мотивация: ВЫСОКАЯ")
elif answers["Готовность"] >= 5:
    print("Мотивация: СРЕДНЯЯ")
else:
    print("Мотивация: НИЗКАЯ")

print("\nВЕРОЯТНЫЕ УБЕЖДЕНИЯ:")

if matched_beliefs:

    for i, (belief, count) in enumerate(
        matched_beliefs[:3],
        start=1
    ):
        print(
            f"{i}. {belief} "
            f"(совпадений: {count})"
        )

else:
    print("Не удалось определить.")

if risk_detected:

    print("\n" + "=" * 70)
    print("ВНИМАНИЕ")
    print("=" * 70)

    print(
        "Выявлены тревожные высказывания."
    )

    answers[
        "Мысли причинить себе вред"
    ] = input(
        "\nЕсть мысли причинить себе вред? "
    )

    answers[
        "Есть план"
    ] = input(
        "Есть конкретный план? "
    )

    answers[
        "Что удерживает"
    ] = input(
        "Что удерживает сейчас? "
    )

print("\nСЛЕДУЮЩИЙ ЛУЧШИЙ ВОПРОС:")

if matched_beliefs:

    main_belief = matched_beliefs[0][0]

    if main_belief == "Я дурак":
        print(
            "Когда впервые решили, "
            "что вы дурак?"
        )

    elif main_belief == "Я слабый":
        print(
            "Когда впервые почувствовали "
            "себя слабым?"
        )

    elif main_belief == "Я неудачник":
        print(
            "После какого события стали "
            "считать себя неудачником?"
        )

    elif main_belief == "Я никому не нужен":
        print(
            "Когда впервые возникло "
            "ощущение одиночества?"
        )

    else:
        print(
            "Когда впервые возникло "
            "это ощущение о себе?"
        )

else:
    print(
        "Что самое страшное может "
        "произойти?"
    )

print("\nГИПОТЕЗА:")

if matched_beliefs:

    print(
        "Вероятно, в основе проблемы "
        f"лежит убеждение: "
        f"'{matched_beliefs[0][0]}'."
    )

else:
    print(
        "Недостаточно данных для гипотезы."
    )

print("\nРЕКОМЕНДУЕТСЯ ДОУТОЧНИТЬ:")

clarify = [
    "Когда впервые появилась проблема",
    "После какого события началась",
    "Что самое страшное может случиться",
    "Что это будет означать о клиенте",
    "Когда впервые возникло это мнение о себе",
    "Кто чаще всего вызывает такую реакцию",
    "Что мешает решить проблему самостоятельно"
]

for item in clarify:
    print("•", item)

filename = (
    "consultation_"
    + datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )
    + ".txt"
)

with open(
    filename,
    "w",
    encoding="utf-8"
) as f:

    f.write("ОТЧЕТ ПО КОНСУЛЬТАЦИИ\n")
    f.write("=" * 70 + "\n\n")

    for q, a in answers.items():
        f.write(f"{q}: {a}\n")

    f.write("\n")
    f.write("=" * 70 + "\n")
    f.write("АНАЛИЗ\n")
    f.write("=" * 70 + "\n\n")

    if matched_beliefs:
        for belief, count in matched_beliefs:
            f.write(
                f"{belief} "
                f"(совпадений: {count})\n"
            )

    if risk_detected:
        f.write(
            "\nОбнаружены кризисные маркеры.\n"
        )

print("\n✅ Консультация сохранена")
print(f"📄 Файл: {filename}")
