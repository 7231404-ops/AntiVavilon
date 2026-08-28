#!/usr/bin/env python3
"""
A18 OS — ROI Engine v1.0

Переводит подтверждённый Case Study
в экономическую модель.

Команды:

    calculate <case_id>
        создать ROI модель

    report <roi_id>
        показать расчёт

    list
        список моделей

    sync
        проверка целостности
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data" / "market_validation"

CASES_FILE = DATA_DIR / "case_studies.json"
ROI_FILE = DATA_DIR / "roi_models.json"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_json(path: Path, default=None):
    if not path.exists():
        return default

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def save_json(path: Path, data):
    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )


def get_case(case_id: int):

    cases = load_json(
        CASES_FILE,
        []
    )

    for case in cases:
        if case.get("id") == case_id:
            return case

    return None


def calculate(case_id: int):

    case = get_case(case_id)

    if not case:
        print(
            "❌ Case не найден"
        )
        raise SystemExit(1)


    print()
    print("=== A18 ROI INPUT ===")
    print()

    try:
        frequency = int(
            input(
                "Количество событий в месяц: "
            )
        )

        hourly_rate = float(
            input(
                "Стоимость часа (₸): "
            )
        )

    except ValueError:
        print(
            "❌ Некорректное число"
        )
        raise SystemExit(1)


    before = float(
        case["before_minutes"]
    )

    after = float(
        case["after_minutes"]
    )


    saved_minutes = before - after

    saved_hours_month = (
        saved_minutes / 60
    ) * frequency

    monthly_value = (
        saved_hours_month *
        hourly_rate
    )

    annual_value = (
        monthly_value * 12
    )


    models = load_json(
        ROI_FILE,
        []
    )

    roi_id = max(
        [
            m.get("id", 0)
            for m in models
        ],
        default=0
    ) + 1


    model = {

        "id": roi_id,

        "case_id": case_id,

        "company":
            case["company"],

        "process":
            case["process"],

        "frequency_month":
            frequency,

        "hourly_rate":
            hourly_rate,

        "saved_minutes_per_event":
            saved_minutes,

        "saved_hours_month":
            saved_hours_month,

        "monthly_value":
            monthly_value,

        "annual_value":
            annual_value,

        "status":
            "calculated",

        "created_at":
            now_iso()
    }


    models.append(model)

    save_json(
        ROI_FILE,
        models
    )


    print()
    print(
        "✅ ROI MODEL CREATED"
    )
    print()

    print(
        f"ROI ID:          {roi_id}"
    )

    print(
        f"Экономия/месяц:  {monthly_value:,.0f} ₸"
    )

    print(
        f"Экономия/год:    {annual_value:,.0f} ₸"
    )



def report(roi_id:int):

    models = load_json(
        ROI_FILE,
        []
    )

    model = next(
        (
            m for m in models
            if m.get("id")==roi_id
        ),
        None
    )


    if not model:
        print(
            "❌ ROI модель не найдена"
        )
        raise SystemExit(1)


    print()
    print(
        "=== A18 ROI MODEL ==="
    )
    print()

    print(
        f"ROI ID:          {model['id']}"
    )

    print(
        f"Компания:        {model['company']}"
    )

    print(
        f"Процесс:         {model['process']}"
    )

    print()

    print(
        f"Экономия события:"
        f" {model['saved_minutes_per_event']:.1f} мин"
    )

    print(
        f"Частота:"
        f" {model['frequency_month']} раз/мес"
    )

    print(
        f"Экономия времени:"
        f" {model['saved_hours_month']:.1f} ч/мес"
    )

    print()

    print(
        f"Стоимость часа:"
        f" {model['hourly_rate']:,.0f} ₸"
    )

    print(
        f"Эффект месяц:"
        f" {model['monthly_value']:,.0f} ₸"
    )

    print(
        f"Эффект год:"
        f" {model['annual_value']:,.0f} ₸"
    )

    print()

    print(
        "STATUS: CALCULATED"
    )



def list_models():

    models = load_json(
        ROI_FILE,
        []
    )

    print()
    print(
        "=== A18 ROI MODELS ==="
    )
    print()

    for m in models:
        print(
            f"[{m['id']}] "
            f"{m['company']} | "
            f"{m['annual_value']:,.0f} ₸/год"
        )



def sync():

    models = load_json(
        ROI_FILE,
        []
    )

    errors=[]

    for m in models:

        if not m.get("case_id"):
            errors.append(
                f"ROI {m.get('id')}: no case"
            )


    print()
    print(
        "=== A18 ROI SYNC ==="
    )
    print()

    print(
        f"Models: {len(models)}"
    )


    if errors:

        for e in errors:
            print(e)

        print(
            "SYNC: FAILED"
        )

        raise SystemExit(1)


    print(
        "✅ Structure OK"
    )

    print(
        "SYNC: PASS"
    )



def main():

    if len(sys.argv)<2:
        return


    cmd=sys.argv[1]


    if cmd=="calculate":

        calculate(
            int(sys.argv[2])
        )

    elif cmd=="report":

        report(
            int(sys.argv[2])
        )

    elif cmd=="list":

        list_models()

    elif cmd=="sync":

        sync()



if __name__=="__main__":
    main()
