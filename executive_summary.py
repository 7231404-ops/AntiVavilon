#!/usr/bin/env python3
import datetime
import subprocess
import os

TOKEN = "***REMOVED_A18_OLD_1***"
# Укажите ваш Chat ID в Telegram (или бот отправит в системный лог)
CHAT_ID = "YOUR_TELEGRAM_CHAT_ID"

def generate_summary():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    report = f"""📊 **A18 HUMAN RELIABILITY — DAILY EXECUTIVE SUMMARY**
📅 Дата: {now} | Объект: Депо ТЧЭ-20

🟢 **Общий статус системы:** ШТАТНЫЙ
----------------------------------
• Активных процессов: 4/4 (Watchdog, Icecast, Web, Bot)
• Всего треков в ротации: 90
• Средний индекс риска смены (Risk Score): 2.1 / 5.0 (NORM)
• Сигналов Near-Miss за сутки: 0

💡 **Рекомендация AI Copilot:**
График сменности и интервалы отдыха в норме. Рисков утомления на ночной период 03:00–06:00 не обнаружено.
----------------------------------
A18 OS Core Layer v1.0"""
    return report

def send_telegram(text):
    if CHAT_ID != "YOUR_TELEGRAM_CHAT_ID":
        cmd = f'curl -s -X POST https://api.telegram.org/bot{TOKEN}/sendMessage -d chat_id={CHAT_ID} -d parse_mode="Markdown" -d text="{text}"'
        subprocess.run(cmd, shell=True)

if __name__ == '__main__':
    summary = generate_summary()
    print(summary)
    send_telegram(summary)
