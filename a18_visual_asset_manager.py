# -*- coding: utf-8 -*-

"""
A18 VISUAL ASSET MANAGER

Управление готовыми визуальными активами
"""

import json
import shutil
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).parent


ASSET_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "assets"
)


ASSET_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def save_asset(
    task_id,
    prompt,
    image=None
):

    folder = (
        ASSET_DIR /
        task_id
    )

    folder.mkdir(
        parents=True,
        exist_ok=True
    )


    with open(
        folder / "prompt.txt",
        "w",
        encoding="utf-8"
    ) as f:
        f.write(prompt)


    meta = {

        "id":
            task_id,

        "created":
            datetime.now()
            .isoformat(),

        "image":
            image,

        "status":
            "ready"

    }


    with open(
        folder / "meta.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            meta,
            f,
            ensure_ascii=False,
            indent=2
        )


    return folder



if __name__ == "__main__":

    print(
        save_asset(
            "test",
            "A18 logistics AI center"
        )
    )
