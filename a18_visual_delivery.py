#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL DELIVERY

Отправка готовых визуальных задач
"""

import json
from pathlib import Path


BASE_DIR = Path(__file__).parent


QUEUE_FILE = (
    BASE_DIR /
    "storage" /
    "visual_queue.json"
)



def load_queue():

    if not QUEUE_FILE.exists():
        return []

    with open(
        QUEUE_FILE,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)



def get_completed():

    result = []

    for item in load_queue():

        if item.get("status") == "completed":

            result.append(item)

    return result



def format_delivery(item):

    return f"""
✅ A18 VISUAL READY

Объект:
{item['subject']}

Профиль:
{item['profile']}

Статус:
COMPLETED

Файл:
{item.get('result_file','не найден')}
"""


if __name__ == "__main__":

    for item in get_completed():

        print(
            format_delivery(item)
        )
