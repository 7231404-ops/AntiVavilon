#!/usr/bin/env python3

"""
A18 TCHE-20 Executive Presentation Builder V2.0

Creates executive presentation from A18 intelligence modules.

Output:
A18_TCHE20_Executive_Report.pptx

"""

import json
from datetime import datetime
from pptx import Presentation


OUTPUT = "A18_TCHE20_Executive_Report.pptx"


def collect_data():

    data = {}

    try:
        import a18_visual_intelligence_engine as engine
        data = engine.build_visual_model()

    except Exception as e:
        data = {
            "error": str(e)
        }

    return data



def add_slide(prs, title, body):

    slide = prs.slides.add_slide(
        prs.slide_layouts[1]
    )

    slide.shapes.title.text = title

    slide.placeholders[1].text = body[:2500]



def build():

    data = collect_data()

    prs = Presentation()


    slides = [

        (
            "A18.SYSTEMS\nТЧЭ-20",

            "Operational Intelligence Layer\n\n"
            "Промышленный контур прозрачности\n\n"
            "Факты эксплуатации → Анализ → "
            "Сигналы → Управленческая информация"
        ),


        (
            "Назначение системы",

            "A18.SYSTEMS формирует слой видимости:\n\n"
            "• сбор фактов\n"
            "• анализ отклонений\n"
            "• подготовка управленческих сигналов\n\n"
            "Без вмешательства в операционное управление"
        ),


        (
            "Роль ТЧЭ-20",

            "Тип: локомотивное подразделение\n\n"

            "Функции:\n"
            "• эксплуатация\n"
            "• техническая готовность\n"
            "• выполнение производственных задач\n\n"

            "Не является владельцем капитала\n"
            "Не принимает инвестиционные решения"
        ),


        (
            "Архитектура A18",

            "ДАННЫЕ\n"
            "↓\n"
            "ОПЕРАЦИОННЫЙ МОНИТОРИНГ\n"
            "↓\n"
            "АНАЛИТИКА\n"
            "↓\n"
            "СИГНАЛЫ\n"
            "↓\n"
            "УПРАВЛЕНЧЕСКАЯ ИНФОРМАЦИЯ"
        ),


        (
            "Операционный статус",

            json.dumps(
                data.get(
                    "intelligence",
                    {}
                ),
                ensure_ascii=False,
                indent=2
            )
        ),


        (
            "Контур активов",

            "Контроль состояния:\n\n"
            "• локомотивы\n"
            "• топливо\n"
            "• эксплуатационная активность\n"
            "• риски использования"
        ),


        (
            "Модель A18",

            "ФАКТЫ\n"
            "↓\n"
            "АНАЛИЗ\n"
            "↓\n"
            "СИГНАЛ\n"
            "↓\n"
            "ОТЧЁТ\n"
            "↓\n"
            "РЕШЕНИЕ НА УРОВНЕ УПРАВЛЕНИЯ"
        ),


        (
            "A18.SYSTEMS",

            "TCHE-20 Executive Intelligence Report\n\n"
            + datetime.now().isoformat()
        )

    ]


    for title, body in slides:
        add_slide(
            prs,
            title,
            body
        )


    prs.save(OUTPUT)



if __name__ == "__main__":

    build()

    print(
        "PRESENTATION_CREATED:",
        OUTPUT
    )
