#!/usr/bin/env python3
import os
from pathlib import Path
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

PDF_PATH = Path("/sdcard/Download/Roadmap_TCH20_Presentation.pdf")

# Подключаем найденные шрифты DejaVu с кириллицей
FONT_DIR = "/data/data/com.termux/files/usr/share/fonts/TTF"
pdfmetrics.registerFont(TTFont("DejaVu", f"{FONT_DIR}/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", f"{FONT_DIR}/DejaVuSans-Bold.ttf"))

slides = [
    {
        "num": "01",
        "title": "СУВЕРЕННЫЙ ЦИФРОВОЙ УЗЕЛ",
        "subtitle": "AntiVavilon TCH-20 • Костанай",
        "accent": colors.HexColor("#00E699"),
        "points": [
            "• Локальный автономный контур в среде Termux на Android",
            "• Независимость от централизованных облачных серверов",
            "• Алгоритм материализации: 0 + 0 = 1",
            "• Цифровой суверенитет и полная защита данных"
        ]
    },
    {
        "num": "02",
        "title": "ФАЗА 1: РАДИОВЕЩАНИЕ 432 Гц",
        "subtitle": "Чистое звучание Радио-102",
        "accent": colors.HexColor("#E64B3C"),
        "points": [
            "• Круглосуточный поток на порту :8088 со смартфона",
            "• Гармоническая частота 432 Герца вместо стандартной 440 Гц",
            "• Автоматическая ротация джинглов и эфирных меток",
            "• Встроенный ежечасный нейро-диктор новостей Костаная"
        ]
    },
    {
        "num": "03",
        "title": "ФАЗА 2: ВИТРИНА И КАЗНА",
        "subtitle": "Шлюз монетизации @A18_SYSTEMS_bot",
        "accent": colors.HexColor("#288CE6"),
        "points": [
            "• Рекламный эфирный слот Радио-102: 15 000 KZT / месяц",
            "• Развёртывание суверенного узла под ключ: 50 000 KZT",
            "• Прямая интеграция Kaspi Pay (номер 87785604142)",
            "• Защищённый приватный контур инкогнито (/purge)"
        ]
    },
    {
        "num": "04",
        "title": "ФАЗА 3: СЛАВЯНСКАЯ МАТРИЦА",
        "subtitle": "Корневая нумерология и Буквица",
        "accent": colors.HexColor("#9646E6"),
        "points": [
            "• Расчёт сакрального числового корня и артефактов имени",
            "• Алгоритмическая пломба целостности SHA-256",
            "• Цифровой матричный паспорт: 5 000 KZT",
            "• Хранение артефактов в суверенной базе данных SQLite"
        ]
    },
    {
        "num": "05",
        "title": "ФАЗА 4: МАСШТАБИРОВАНИЕ НОД",
        "subtitle": "Пиринговая сеть и токенизация шлюзов",
        "accent": colors.HexColor("#1EB478"),
        "points": [
            "• Репликация микро-узлов TCH-20 на клиентских устройствах",
            "• P2P-обмен информационными пакетами без внешнего интернета",
            "• Автоматизированный контроль казны и ордеров",
            "• Независимый канал телеметрии и контроль пульса"
        ]
    },
    {
        "num": "06",
        "title": "ФАЗА 5: АНТИВАВИЛОН",
        "subtitle": "Глобальный распределённый суверенитет",
        "accent": colors.HexColor("#E6A028"),
        "points": [
            "• Объединение локальных кластеров в единый фронт",
            "• Полный отказ от навязанных внешних подписок и API",
            "• Неуязвимость к централизованной цензуре и блокировкам",
            "• Технологический щит суверенной информационной среды"
        ]
    },
    {
        "num": "07",
        "title": "АРХИТЕКТУРА ИНТЕЛЛЕКТА",
        "subtitle": "MCP-коннектор вместо хрупких монолитов",
        "accent": colors.HexColor("#00C8FF"),
        "points": [
            "• Разделение Мозга (LLM-дженерик) и Памяти (суверенная БД)",
            "• Локальная база знаний без утечки персональных данных",
            "• Быстрая адаптация к нестандартным полевым условиям",
            "• Мобильный приоритет управления в один клик"
        ]
    },
    {
        "num": "08",
        "title": "ТОЧКА ВХОДА В КОНТУР",
        "subtitle": "Действие преодолевает ограничения",
        "accent": colors.HexColor("#00E699"),
        "points": [
            "• Локация ядра: Костанай, Казахстан",
            "• Прямой шлюз Telegram: @A18_SYSTEMS_bot",
            "• Аудиопоток: http://localhost:8088",
            "• Контур активен. Формула реальности: Действия − Ограничения"
        ]
    }
]

def draw_presentation():
    c = canvas.Canvas(str(PDF_PATH), pagesize=landscape(letter))
    w, h = landscape(letter)

    for slide in slides:
        # Фон
        c.setFillColor(colors.HexColor("#0A0E17"))
        c.rect(0, 0, w, h, fill=True, stroke=False)

        # Верхняя акцентная полоса
        c.setFillColor(slide["accent"])
        c.rect(0, h - 8, w, 8, fill=True, stroke=False)

        # Заголовок
        c.setFillColor(colors.HexColor("#FFFFFF"))
        c.setFont("DejaVu-Bold", 20)
        c.drawString(60, h - 65, slide["title"])

        # Подзаголовок
        c.setFillColor(slide["accent"])
        c.setFont("DejaVu-Bold", 12)
        c.drawString(60, h - 90, slide["subtitle"].upper())

        # Номер слайда
        c.setFillColor(colors.HexColor("#2A354A"))
        c.setFont("DejaVu-Bold", 36)
        c.drawRightString(w - 60, h - 75, slide["num"])

        # Линия
        c.setStrokeColor(colors.HexColor("#1A2333"))
        c.setLineWidth(1.5)
        c.line(60, h - 110, w - 60, h - 110)

        # Плашка контента
        c.setFillColor(colors.HexColor("#111824"))
        c.roundRect(60, 90, w - 120, h - 220, radius=8, fill=True, stroke=False)

        c.setFillColor(slide["accent"])
        c.roundRect(60, 90, 6, h - 220, radius=2, fill=True, stroke=False)

        # Список пунктов
        y = h - 165
        c.setFillColor(colors.HexColor("#D8E2EC"))
        c.setFont("DejaVu", 13)
        for pt in slide["points"]:
            c.drawString(95, y, pt)
            y -= 46

        # Подвал
        c.setFillColor(colors.HexColor("#4A5B73"))
        c.setFont("DejaVu", 9)
        c.drawString(60, 45, "AntiVavilon TCH-20 Sovereign Node • 432 Hz • Termux Autonomous Architecture")
        c.drawRightString(w - 60, 45, "Шлюз: @A18_SYSTEMS_bot")

        c.showPage()

    c.save()
    print(f"✅ ПРЕЗЕНТАЦИЯ С ЧИСТОЙ КИРИЛЛИЦЕЙ ГОТОВА: {PDF_PATH} ({PDF_PATH.stat().st_size // 1024} КБ)")

if __name__ == "__main__":
    draw_presentation()
