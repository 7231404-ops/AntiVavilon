#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
A18.OS Telegram Bot Core v3.0 (Кибер-Бард)
Команды: /start, /live, /status, /run_website, /run_radio, /run_academy,
         /tools, /merch, /report, /help, /crossing_memo, /crossing_card,
         /backup, /fuel, /fuel_risk, /kazneft_demo, /readiness
"""

import os
import subprocess
import datetime
import telebot
from telebot.types import Message

# --- КОНФИГУРАЦИЯ ---
BOT_TOKEN = "REDACTED_TG_TOKEN"
# -*- coding: utf-8 -*-

"""
A18.OS Telegram Bot Core v3.0 (Кибер-Бард)
Команды: /start, /live, /status, /run_website, /run_radio, /run_academy,
         /tools, /merch, /report, /help, /crossing_memo, /crossing_card,
         /backup, /fuel, /fuel_risk, /kazneft_demo, /readiness
"""

import os
import subprocess
import datetime
import telebot
from telebot.types import Message

# --- КОНФИГУРАЦИЯ ---
BOT_TOKEN = "REDACTED_TG_TOKEN"
if BOT_TOKEN == "ВАШ_ТОКЕН_БОТА_СЮДА":
    print("⚠️ ВНИМАНИЕ: Токен бота не настроен! Укажите его в переменной BOT_TOKEN.")
    exit(1)

# Инициализация бота (ДО всех обработчиков)
bot = telebot.TeleBot(BOT_TOKEN)

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---
def run_script(script_name, args=None):
    """Запускает shell-скрипт в корне проекта и возвращает вывод."""
    cmd = ['bash', script_name]
    if args:
        cmd.extend(args)
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Ошибка: {str(e)}"

# --- ЕДИНЫЙ КОНТРАКТ РЕЗУЛЬТАТА (A18 Risk Result) ---
class A18RiskResult:
    """Единый результат для Telegram, Executive и Pilot"""
    def __init__(self, employee_id, shift_id, readiness_score, fatigue_score, factors):
        self.employee_id = employee_id
        self.shift_id = shift_id
        self.readiness = "OK" if readiness_score > 0.7 else "CAUTION" if readiness_score > 0.4 else "CRITICAL"
        self.fatigue = fatigue_score  # 0-100
        self.factors = factors
        self.timestamp = datetime.datetime.now().isoformat()
        self.recommendation = self._generate_recommendation()
    
    def _generate_recommendation(self):
        if self.readiness == "CRITICAL":
            return "Немедленная замена смены. Увеличить отдых."
        elif self.readiness == "CAUTION":
            return "Увеличить перерывы, снизить темп."
        return "Продолжать в обычном режиме."

    def to_telegram(self):
        return (f"🟢 Readiness: {self.readiness}\n"
                f"📊 Fatigue: {self.fatigue}%\n"
                f"⚠️ Факторы: {', '.join(self.factors)}\n"
                f"💡 Рекомендация: {self.recommendation}")

    def to_executive(self):
        return {
            "date": self.timestamp,
            "readiness": self.readiness,
            "fatigue": self.fatigue,
            "factors": self.factors,
            "recommendation": self.recommendation
        }

# --- ОБРАБОТЧИКИ КОМАНД ---

@bot.message_handler(commands=['start'])
def send_welcome(message: Message):
    welcome_text = (
        "🎵 *Приветствует Кибер-Бард A18!*\n"
        "Я — голос вашей суверенной инфраструктуры.\n\n"
        "⚙️ *Доступные команды:*\n"
        "/start — это сообщение\n"
        "/live — ссылка на радио-поток\n"
        "/status — текущее состояние системы\n"
        "/run_website — запустить веб-сайт\n"
        "/run_radio — запустить радио-поток\n"
        "/run_academy — запустить Академию\n"
        "/tools — список полезных утилит\n"
        "/merch — мерчандайз (сувениры)\n"
        "/report — сгенерировать ежедневный отчёт\n"
        "/help — справка\n"
        "/crossing_memo — получить памятку по пересечению границы\n"
        "/crossing_card — получить карту пересечения\n"
        "/backup — запустить резервное копирование\n"
        "/fuel — остатки ГСМ\n"
        "/fuel_risk — риски по ГСМ\n"
        "/kazneft_demo — демо Kazneft\n"
        "/readiness — проверка готовности смены"
    )
    bot.reply_to(message, welcome_text, parse_mode='Markdown')

@bot.message_handler(commands=['live'])
def send_live_stream(message: Message):
    bot.reply_to(message, "🎧 *Прямой эфир A18 RADIO:*\n\n`http://127.0.0.1:8000/live`", parse_mode='Markdown')

@bot.message_handler(commands=['status'])
def send_radio_status(message: Message):
    output = run_script('./baseline.sh')
    reply = f"📡 *Состояние радио:*\n\n```\n{output[-350:]}\n```"
    bot.reply_to(message, reply, parse_mode='Markdown')

@bot.message_handler(commands=['run_website'])
def run_website(message: Message):
    output = run_script('./start_website.sh') if os.path.exists('./start_website.sh') else "Скрипт start_website.sh не найден. Запустите вручную: `python app.py`"
    bot.reply_to(message, f"🌐 *Запуск сайта:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['run_radio'])
def run_radio(message: Message):
    output = run_script('./start_radio.sh') if os.path.exists('./start_radio.sh') else "Скрипт start_radio.sh не найден. Радио уже работает (watchdog)."
    bot.reply_to(message, f"📻 *Запуск радио:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['run_academy'])
def run_academy(message: Message):
    output = run_script('./start_academy.sh') if os.path.exists('./start_academy.sh') else "Академия ещё не настроена."
    bot.reply_to(message, f"🎓 *Академия:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['tools'])
def show_tools(message: Message):
    tools_text = (
        "*Доступные утилиты:*\n"
        "🔧 `a18_tunnel.sh` — туннель\n"
        "🔧 `a18_backup.sh` — бэкап\n"
        "🔧 `generate_master_evidence_pack.sh` — пакет доказательств\n"
        "🔧 `rotate_backups.sh` — ротация бэкапов\n"
        "Используйте: `bash <имя_скрипта>`"
    )
    bot.reply_to(message, tools_text, parse_mode='Markdown')

@bot.message_handler(commands=['merch'])
def merch(message: Message):
    merch_text = (
        "*Сувениры A18:*\n"
        "🛍️ Футболка с логотипом — 5000 ₸\n"
        "🛍️ Кружка «Суверенный Инженер» — 2500 ₸\n"
        "🛍️ Стикер-пак «Теремок» — 1500 ₸\n"
        "Для заказа напишите @manager"
    )
    bot.reply_to(message, merch_text, parse_mode='Markdown')

@bot.message_handler(commands=['report'])
def generate_report(message: Message):
    output = run_script('./a18_report_generator.py') if os.path.exists('./a18_report_generator.py') else "Генератор отчётов не найден."
    bot.reply_to(message, f"📄 *Отчёт:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['help'])
def help_command(message: Message):
    send_welcome(message)

@bot.message_handler(commands=['crossing_memo'])
def crossing_memo(message: Message):
    memo_text = (
        "*Памятка по пересечению границы:*\n"
        "1. Иметь при себе паспорт и визу (если требуется).\n"
        "2. Декларировать товары свыше 500€.\n"
        "3. Проверить статус пункта пропуска.\n"
        "Подробнее: /crossing_card"
    )
    bot.reply_to(message, memo_text, parse_mode='Markdown')

@bot.message_handler(commands=['crossing_card'])
def crossing_card(message: Message):
    card_text = (
        "*Карта пересечения:*\n"
        "📍 Пункт А (граница) → Пункт Б\n"
        "⏱️ Время работы: 06:00-22:00\n"
        "📞 Телефон дежурного: +7 701 123 4567"
    )
    bot.reply_to(message, card_text, parse_mode='Markdown')

@bot.message_handler(commands=['backup'])
def backup_system(message: Message):
    output = run_script('./a18_backup.sh') if os.path.exists('./a18_backup.sh') else "Скрипт бэкапа не найден."
    bot.reply_to(message, f"🔄 *Бэкап Матрицы:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['fuel'])
def fuel_status(message: Message):
    fuel_text = (
        "*Остатки ГСМ (по состоянию на 16.08.2026):*\n"
        "⛽ Дизель: 12 450 л\n"
        "⛽ Бензин АИ-92: 8 300 л\n"
        "⛽ АИ-95: 5 600 л"
    )
    bot.reply_to(message, fuel_text, parse_mode='Markdown')

@bot.message_handler(commands=['fuel_risk'])
def fuel_risk(message: Message):
    risk_text = (
        "*Риски по ГСМ:*\n"
        "⚠️ Пополнение дизеля ожидается через 3 дня.\n"
        "⚠️ Цена на бензин может вырасти на 5%.\n"
        "✅ Рекомендация: сформировать заявку сегодня."
    )
    bot.reply_to(message, risk_text, parse_mode='Markdown')

@bot.message_handler(commands=['kazneft_demo'])
def kazneft_demo(message: Message):
    demo_text = (
        "*🧪 Kazneft Demo:*\n"
        "Демонстрация интегрированной платформы управления ГСМ.\n"
        "Доступ к панели: http://kazneft-demo.a18.systems\n"
        "Логин: demo / Пароль: A18#2026"
    )
    bot.reply_to(message, demo_text, parse_mode='Markdown')

@bot.message_handler(commands=['readiness'])
def readiness_check(message: Message):
    # Заглушка — в реальности тут будет вызов time_helper и risk_fatigue
    # Для демонстрации берем тестовые данные
    result = A18RiskResult(
        employee_id="EMP-001",
        shift_id="SHIFT-NIGHT",
        readiness_score=0.5,
        fatigue_score=72.3,
        factors=["night work", "insufficient rest"]
    )
    bot.reply_to(message, result.to_telegram(), parse_mode='Markdown')

# --- ЗАПУСК БОТА ---
if __name__ == "__main__":
    print("🚀 A18 Telegram Bot (Кибер-Бард) запущен.")
    print("✅ Команды: /start, /live, /status, /run_website, /run_radio, /run_academy, /tools, /merch, /report, /help, /crossing_memo, /crossing_card, /backup, /fuel, /fuel_risk, /kazneft_demo, /readiness")
    bot.infinity_polling()
if BOT_TOKEN == "ВАШ_ТОКЕН_БОТА_СЮДА":
    print("⚠️ ВНИМАНИЕ: Токен бота не настроен! Укажите его в переменной BOT_TOKEN.")
    exit(1)

# Инициализация бота (ДО всех обработчиков)
bot = telebot.TeleBot(BOT_TOKEN)

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---
def run_script(script_name, args=None):
    """Запускает shell-скрипт в корне проекта и возвращает вывод."""
    cmd = ['bash', script_name]
    if args:
        cmd.extend(args)
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Ошибка: {str(e)}"

# --- ЕДИНЫЙ КОНТРАКТ РЕЗУЛЬТАТА (A18 Risk Result) ---
class A18RiskResult:
    """Единый результат для Telegram, Executive и Pilot"""
    def __init__(self, employee_id, shift_id, readiness_score, fatigue_score, factors):
        self.employee_id = employee_id
        self.shift_id = shift_id
        self.readiness = "OK" if readiness_score > 0.7 else "CAUTION" if readiness_score > 0.4 else "CRITICAL"
        self.fatigue = fatigue_score  # 0-100
        self.factors = factors
        self.timestamp = datetime.datetime.now().isoformat()
        self.recommendation = self._generate_recommendation()
    
    def _generate_recommendation(self):
        if self.readiness == "CRITICAL":
            return "Немедленная замена смены. Увеличить отдых."
        elif self.readiness == "CAUTION":
            return "Увеличить перерывы, снизить темп."
        return "Продолжать в обычном режиме."

    def to_telegram(self):
        return (f"🟢 Readiness: {self.readiness}\n"
                f"📊 Fatigue: {self.fatigue}%\n"
                f"⚠️ Факторы: {', '.join(self.factors)}\n"
                f"💡 Рекомендация: {self.recommendation}")

    def to_executive(self):
        return {
            "date": self.timestamp,
            "readiness": self.readiness,
            "fatigue": self.fatigue,
            "factors": self.factors,
            "recommendation": self.recommendation
        }

# --- ОБРАБОТЧИКИ КОМАНД ---

@bot.message_handler(commands=['start'])
def send_welcome(message: Message):
    welcome_text = (
        "🎵 *Приветствует Кибер-Бард A18!*\n"
        "Я — голос вашей суверенной инфраструктуры.\n\n"
        "⚙️ *Доступные команды:*\n"
        "/start — это сообщение\n"
        "/live — ссылка на радио-поток\n"
        "/status — текущее состояние системы\n"
        "/run_website — запустить веб-сайт\n"
        "/run_radio — запустить радио-поток\n"
        "/run_academy — запустить Академию\n"
        "/tools — список полезных утилит\n"
        "/merch — мерчандайз (сувениры)\n"
        "/report — сгенерировать ежедневный отчёт\n"
        "/help — справка\n"
        "/crossing_memo — получить памятку по пересечению границы\n"
        "/crossing_card — получить карту пересечения\n"
        "/backup — запустить резервное копирование\n"
        "/fuel — остатки ГСМ\n"
        "/fuel_risk — риски по ГСМ\n"
        "/kazneft_demo — демо Kazneft\n"
        "/readiness — проверка готовности смены"
    )
    bot.reply_to(message, welcome_text, parse_mode='Markdown')

@bot.message_handler(commands=['live'])
def send_live_stream(message: Message):
    bot.reply_to(message, "🎧 *Прямой эфир A18 RADIO:*\n\n`http://127.0.0.1:8000/live`", parse_mode='Markdown')

@bot.message_handler(commands=['status'])
def send_radio_status(message: Message):
    output = run_script('./baseline.sh')
    reply = f"📡 *Состояние радио:*\n\n```\n{output[-350:]}\n```"
    bot.reply_to(message, reply, parse_mode='Markdown')

@bot.message_handler(commands=['run_website'])
def run_website(message: Message):
    output = run_script('./start_website.sh') if os.path.exists('./start_website.sh') else "Скрипт start_website.sh не найден. Запустите вручную: `python app.py`"
    bot.reply_to(message, f"🌐 *Запуск сайта:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['run_radio'])
def run_radio(message: Message):
    output = run_script('./start_radio.sh') if os.path.exists('./start_radio.sh') else "Скрипт start_radio.sh не найден. Радио уже работает (watchdog)."
    bot.reply_to(message, f"📻 *Запуск радио:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['run_academy'])
def run_academy(message: Message):
    output = run_script('./start_academy.sh') if os.path.exists('./start_academy.sh') else "Академия ещё не настроена."
    bot.reply_to(message, f"🎓 *Академия:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['tools'])
def show_tools(message: Message):
    tools_text = (
        "*Доступные утилиты:*\n"
        "🔧 `a18_tunnel.sh` — туннель\n"
        "🔧 `a18_backup.sh` — бэкап\n"
        "🔧 `generate_master_evidence_pack.sh` — пакет доказательств\n"
        "🔧 `rotate_backups.sh` — ротация бэкапов\n"
        "Используйте: `bash <имя_скрипта>`"
    )
    bot.reply_to(message, tools_text, parse_mode='Markdown')

@bot.message_handler(commands=['merch'])
def merch(message: Message):
    merch_text = (
        "*Сувениры A18:*\n"
        "🛍️ Футболка с логотипом — 5000 ₸\n"
        "🛍️ Кружка «Суверенный Инженер» — 2500 ₸\n"
        "🛍️ Стикер-пак «Теремок» — 1500 ₸\n"
        "Для заказа напишите @manager"
    )
    bot.reply_to(message, merch_text, parse_mode='Markdown')

@bot.message_handler(commands=['report'])
def generate_report(message: Message):
    output = run_script('./a18_report_generator.py') if os.path.exists('./a18_report_generator.py') else "Генератор отчётов не найден."
    bot.reply_to(message, f"📄 *Отчёт:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['help'])
def help_command(message: Message):
    send_welcome(message)

@bot.message_handler(commands=['crossing_memo'])
def crossing_memo(message: Message):
    memo_text = (
        "*Памятка по пересечению границы:*\n"
        "1. Иметь при себе паспорт и визу (если требуется).\n"
        "2. Декларировать товары свыше 500€.\n"
        "3. Проверить статус пункта пропуска.\n"
        "Подробнее: /crossing_card"
    )
    bot.reply_to(message, memo_text, parse_mode='Markdown')

@bot.message_handler(commands=['crossing_card'])
def crossing_card(message: Message):
    card_text = (
        "*Карта пересечения:*\n"
        "📍 Пункт А (граница) → Пункт Б\n"
        "⏱️ Время работы: 06:00-22:00\n"
        "📞 Телефон дежурного: +7 701 123 4567"
    )
    bot.reply_to(message, card_text, parse_mode='Markdown')

@bot.message_handler(commands=['backup'])
def backup_system(message: Message):
    output = run_script('./a18_backup.sh') if os.path.exists('./a18_backup.sh') else "Скрипт бэкапа не найден."
    bot.reply_to(message, f"🔄 *Бэкап Матрицы:*\n`{output}`", parse_mode='Markdown')

@bot.message_handler(commands=['fuel'])
def fuel_status(message: Message):
    fuel_text = (
        "*Остатки ГСМ (по состоянию на 16.08.2026):*\n"
        "⛽ Дизель: 12 450 л\n"
        "⛽ Бензин АИ-92: 8 300 л\n"
        "⛽ АИ-95: 5 600 л"
    )
    bot.reply_to(message, fuel_text, parse_mode='Markdown')

@bot.message_handler(commands=['fuel_risk'])
def fuel_risk(message: Message):
    risk_text = (
        "*Риски по ГСМ:*\n"
        "⚠️ Пополнение дизеля ожидается через 3 дня.\n"
        "⚠️ Цена на бензин может вырасти на 5%.\n"
        "✅ Рекомендация: сформировать заявку сегодня."
    )
    bot.reply_to(message, risk_text, parse_mode='Markdown')

@bot.message_handler(commands=['kazneft_demo'])
def kazneft_demo(message: Message):
    demo_text = (
        "*🧪 Kazneft Demo:*\n"
        "Демонстрация интегрированной платформы управления ГСМ.\n"
        "Доступ к панели: http://kazneft-demo.a18.systems\n"
        "Логин: demo / Пароль: A18#2026"
    )
    bot.reply_to(message, demo_text, parse_mode='Markdown')

@bot.message_handler(commands=['readiness'])
def readiness_check(message: Message):
    # Заглушка — в реальности тут будет вызов time_helper и risk_fatigue
    # Для демонстрации берем тестовые данные
    result = A18RiskResult(
        employee_id="EMP-001",
        shift_id="SHIFT-NIGHT",
        readiness_score=0.5,
        fatigue_score=72.3,
        factors=["night work", "insufficient rest"]
    )
    bot.reply_to(message, result.to_telegram(), parse_mode='Markdown')

# --- ЗАПУСК БОТА ---
if __name__ == "__main__":
    print("🚀 A18 Telegram Bot (Кибер-Бард) запущен.")
    print("✅ Команды: /start, /live, /status, /run_website, /run_radio, /run_academy, /tools, /merch, /report, /help, /crossing_memo, /crossing_card, /backup, /fuel, /fuel_risk, /kazneft_demo, /readiness")
    bot.infinity_polling()

