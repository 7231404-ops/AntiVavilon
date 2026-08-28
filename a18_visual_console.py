# -*- coding: utf-8 -*-

"""
A18 VISUAL CONSOLE
"""

from visual_registry import list_visuals


def visual_status():

    items = list_visuals()

    total = len(items)

    queued = 0
    completed = 0

    for i in items:

        if i.get("status") == "queued":
            queued += 1

        if i.get("status") == "completed":
            completed += 1


    return f"""
🎨 A18 VISUAL STATUS

Всего задач: {total}

🟢 Completed: {completed}
🟡 Queued: {queued}
"""


def visual_last():

    items = list_visuals()

    if not items:
        return "Нет визуальных активов"


    item = items[-1]


    return f"""
🎨 ПОСЛЕДНИЙ ВИЗУАЛ

Объект:
{item['client']}

Профиль:
{item['profile']}

Статус:
{item['status']}

Файл:
{item.get('source_file')}
"""


def visual_client(name):

    items = list_visuals()

    found = [
        x for x in items
        if name.lower() in x["client"].lower()
    ]

    return f"""
📂 ИСТОРИЯ КЛИЕНТА

{name}

Визуалов:
{len(found)}
"""


if __name__ == "__main__":

    print(visual_status())
    print(visual_last())
