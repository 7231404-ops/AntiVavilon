# -*- coding: utf-8 -*-
import os

html_content = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Паспорт Системы Живучести А18</title>
    <style>
        body { font-family: sans-serif; background-color: #f4f7f6; color: #2b2b2b; padding: 20px; line-height: 1.6; }
        .banner { border: 2px solid #1a3a2a; padding: 20px; background-color: #e2ece9; text-align: center; margin-bottom: 25px; }
        h1 { color: #1a3a2a; margin: 0 0 10px 0; text-transform: uppercase; }
        h2 { color: #1a3a2a; border-left: 5px solid #1a3a2a; padding-left: 10px; margin-top: 25px; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th { background-color: #1a3a2a; color: white; padding: 10px; text-align: left; }
        td { padding: 10px; border: 1px solid #ccdad4; background-color: white; }
        tr:nth-child(even) td { background-color: #f9fbfb; }
        .alert { border: 1px solid #b13434; background-color: #fdf2f2; padding: 15px; margin: 20px 0; }
        .code { font-family: monospace; background-color: #222; color: #00ff00; padding: 10px; display: block; word-break: break-all; }
    </style>
</head>
<body>
    <div class="banner">
        <h1>ТЕХНИЧЕСКИЙ ПАСПОРТ БЕЗОПАСНОСТИ А18</h1>
        <p><strong>Контур: Anti-Vavilon | Владелец: Сергей Петрович | Дата: 2026-07-20</strong></p>
    </div>

    <p>Настоящий документ фиксирует завершение полного цикла стабилизации, проверки и архивации комплекса <strong>А18.SYSTEMS ANDON DISPATCHER v3.5</strong>.</p>

    <h2>1. Верифицированные Артефакты Восстановления (Эшелон 2)</h2>
    <table>
        <tr><th>Тип артефакта</th><th>Физический путь на носителе</th><th>Статус</th></tr>
        <tr><td><strong>Полный снимок проекта</strong></td><td>/sdcard/AntiVavilon_Backups/system_root_a18_20260720_081538.tar.gz</td><td>🟢 В ЛАДУ (OK)</td></tr>
        <tr><td><strong>Файл верификации хэша</strong></td><td>/sdcard/AntiVavilon_Backups/system_root_a18_20260720_081538.tar.gz.sha256</td><td>🟢 ЗАФИКСИРОВАН</td></tr>
    </table>

    <p><strong>Контрольная сумма сигнатуры SHA-256:</strong></p>
    <span class="code">91b34c9f80f429d1bb7f196882a8b765d370a57f617b6abd0fb2d9aa18d58758</span>

    <h2>2. Коммерческая Матрица Целей в СУБД Mustang Light</h2>
    <p>В СУБД записаны 7 стратегических узлов для монетизации по алгоритму 0+0=1:</p>
    <table>
        <tr><th>ID</th><th>Стратегический узел</th><th>Сектор</th><th>Статус контакта</th></tr>
        <tr><td>4</td><td>АО Мангистаумунайгаз (РМЗ)</td><td>Нефтегаз</td><td>Холодный контакт</td></tr>
        <tr><td>5</td><td>ТОО Корпорация Сайман</td><td>Приборостроение</td><td>Холодный контакт</td></tr>
        <tr><td>6</td><td>АО КТЖ - Грузовые перевозки (ЦУП)</td><td>Транспортная логистика</td><td>Выход на ЛПР</td></tr>
        <tr><td>7</td><td>Казахстан Парамаунт Инжиниринг</td><td>Оборонная промышленность</td><td>Анализ потенциала</td></tr>
        <tr><td>8</td><td>ТОО Костанайский Мелькомбинат</td><td>Агропром / Элеватор</td><td>Холодный контакт</td></tr>
        <tr><td>9</td><td>ТОО СарыаркаАвтоПром</td><td>Машиностроение</td><td>Анализ потенциала</td></tr>
        <tr><td>10</td><td>СЭЗ Хоргос (Сухой порт)</td><td>Международная логистика</td><td>В разработке</td></tr>
    </table>

    <div class="alert">
        <strong>КРИТИЧЕСКОЕ ПРАВИЛО:</strong> Архив содержит конфиденциальные параметры среды (.env) и токены. Загрузка в открытые облака без шифрования запрещена.
    </div>
</body>
</html>
"""

with open("a18_passport_security.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("🟢 HTML-паспорт системы живучести успешно сформирован в файле: a18_passport_security.html")
