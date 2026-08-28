#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
A18 OS — First Market Validation Tracker v1.1

Назначение:
Фиксация первых рыночных сигналов:

- контакты;
- ответы;
- согласие показать процесс;
- карта рынка.

Контур:

market_targets.json
        ↓
tracker.py
        ↓
leads.json
        ↓
A18 Audit
        ↓
Mustang Core
"""


import os
import json
import sys


BASE_DIR = os.path.expanduser("~/AntiVavilon")

DATA_DIR = os.path.join(
    BASE_DIR,
    "data",
    "market_validation"
)


LEADS_FILE = os.path.join(
    DATA_DIR,
    "leads.json"
)


TARGETS_FILE = os.path.join(
    DATA_DIR,
    "market_targets.json"
)


def ensure_storage():

    os.makedirs(
        DATA_DIR,
        exist_ok=True
    )


    if not os.path.exists(LEADS_FILE):

        data = {
            "campaign": "A18 First Market Validation Day",
            "status": "active",
            "contacts": []
        }

        save_json(
            LEADS_FILE,
            data
        )



def load_json(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)



def save_json(path, data):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )



def add_test_contact():

    data = load_json(
        LEADS_FILE
    )


    contact = {

        "name": "TEST_CONTACT",

        "status": "agreed",

        "note": "Тестовый процесс A18 Audit"

    }


    data["contacts"].append(
        contact
    )


    save_json(
        LEADS_FILE,
        data
    )


    print(
        "✅ Контакт добавлен:"
    )

    print(
        contact["name"]
    )



def report():

    data = load_json(
        LEADS_FILE
    )


    contacts = data.get(
        "contacts",
        []
    )


    total = len(
        contacts
    )


    interested = len(
        [
            c for c in contacts
            if c.get("status") == "interested"
        ]
    )


    agreed = len(
        [
            c for c in contacts
            if c.get("status") == "agreed"
        ]
    )


    print()
    print(
        "=== A18 MARKET VALIDATION REPORT ==="
    )

    print()

    print(
        f"Всего контактов: {total}"
    )

    print(
        f"Заинтересовались: {interested}"
    )

    print(
        f"Согласились показать процесс: {agreed}"
    )

    print()


    if agreed > 0:

        print(
            "🟢 Первый рыночный сигнал получен"
        )

    else:

        print(
            "🟡 Ожидание первого процесса"
        )



def show_contacts():

    data = load_json(
        LEADS_FILE
    )


    contacts = data.get(
        "contacts",
        []
    )


    print()

    print(
        "=== CONTACTS ==="
    )


    for c in contacts:

        print(
            f"- {c['name']} | {c['status']}"
        )



def show_targets():

    if not os.path.exists(
        TARGETS_FILE
    ):

        print(
            "❌ market_targets.json не найден"
        )

        return



    data = load_json(
        TARGETS_FILE
    )


    print()

    print(
        "=== A18 MARKET TARGETS ==="
    )

    print()


    for item in data["categories"]:

        print(
            f"{item['id']}. {item['name']} | {item['priority']}"
        )


        print(
            "Боли:"
        )


        for pain in item["pain_points"]:

            print(
                f" - {pain}"
            )


        print()



def help_menu():

    print(
        "Команды:"
    )

    print(
        " test     - тестовая запись"
    )

    print(
        " report   - отчёт"
    )

    print(
        " contacts - список контактов"
    )

    print(
        " targets  - карта рынка"
    )



if __name__ == "__main__":


    ensure_storage()


    if len(sys.argv) > 1:


        command = sys.argv[1]


        if command == "test":

            add_test_contact()


        elif command == "report":

            report()


        elif command == "contacts":

            show_contacts()


        elif command == "targets":

            show_targets()


        else:

            help_menu()


    else:

        report()
