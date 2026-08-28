#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL REGISTRY v1.0

Реестр визуальных активов A18.SYSTEMS

Хранит:
- клиент
- профиль
- prompt
- статус
- файл результата
- время создания
"""

import json
import time
import uuid
from pathlib import Path


BASE_DIR = Path(__file__).parent

REGISTRY_DIR = (
    BASE_DIR /
    "storage" /
    "visual_registry"
)

REGISTRY_DIR.mkdir(
    parents=True,
    exist_ok=True
)


INDEX_FILE = (
    REGISTRY_DIR /
    "index.json"
)


def load_index():

    if not INDEX_FILE.exists():
        return []

    with open(
        INDEX_FILE,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)



def save_index(data):

    with open(
        INDEX_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )



def register_visual(
    client,
    profile,
    prompt,
    status="queued",
    source_file=None
):

    item = {

        "id":
            str(uuid.uuid4()),

        "created":
            time.time(),

        "client":
            client,

        "profile":
            profile,

        "status":
            status,

        "prompt":
            prompt,

        "source_file":
            source_file
    }


    index = load_index()

    index.append(item)

    save_index(index)


    return item



def list_visuals():

    return load_index()



def find_client(name):

    result = []

    for item in load_index():

        if name.lower() in item["client"].lower():

            result.append(item)

    return result



if __name__ == "__main__":


    test = register_visual(

        client=
        "ТОО Костанай-Транс",

        profile=
        "logistics",

        prompt=
        "A18 logistics AI control center",

        source_file=
        "storage/visuals/v11/92bc995d.json"
    )


    print(
        json.dumps(
            test,
            ensure_ascii=False,
            indent=2
        )
    )
