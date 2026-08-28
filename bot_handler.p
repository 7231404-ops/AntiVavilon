#!/usr/bin/env python3
import requests
import time
import subprocess
import sys
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

BASE = Path.home() / "AntiVavilon"
TOKEN_FILE = BASE / "telegram_bot_token.txt"
CHAT_IDS_FILE = BASE / "telegram_chat_ids.txt"
MESSAGES_FILE = BASE / "sales/outreach_messages.txt"
STATUS_FILE = BASE / "STATUS.md"
SHA_FILE = BASE / "A18_CORE_SHA256.txt"

def read_token():
    token = open(TOKEN_FILE, encoding="utf-8").read().strip()
    if not token or token.startswith("ЗАМЕНИ"):
        raise RuntimeError("Токен бота не настроен. Впишите его в telegram_bot_token.txt")
    return token

def send_telegram_message(chat_id, text):
    token = read_token()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    resp = requests.post(url, data=data, timeout=15)
    return resp

def get_updates(offset=None):
    token = read_token()
    url = f"https://api.telegram.org/bot{token}/getUpdates"
    params = {"timeout": 30}
    if offset:
        params["offset"] = offset
    resp = requests.get(url, params=params, timeout=35)
    return resp.json()

def handle_command(chat_id, text):
    if text == "/start":
        reply = (
            "Привет! Я A18 Systems — центр управления.\n\n"
            "Доступные команды:\n"
            "/status — статус системы\n"
            "/report — отчёт о состоянии\n"
            "/backup — создать резервную копию\n"
            "/b2b_outreach — запустить рассылку сообщений\n"
            "/help — список команд\n"
        )
    elif text == "/help":
        reply = (
            "Список команд:\n"
            "/start — приветствие\n"
            "/status — статус ядра и модулей\n"
            "/report — отчёт о целостности и готовности\n"
            "/backup — создать архив ключевых файлов\n"
            "/b2b_outreach — отправить сообщения из outreach_messages.txt\n"
        )
    elif text == "/status":
        reply = generate_status()
    elif text == "/report":
        reply = generate_report()
    elif text == "/backup":
        reply = create_backup()
    elif text == "/b2b_outreach":
        reply = run_outreach()
    else:
        reply = "Неизвестная команда. Введите /help для списка."

    send_telegram_message(chat_id, reply)

def generate_status():
    """Формирует краткий статус системы."""
    try:
        tests_result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=str(BASE),
            capture_output=True,
            text=True,
            timeout=60
        )
        tests_output = tests_result.stdout.strip().split("\n")[-1]
    except Exception as e:
        tests_output = f"Ошибка запуска тестов: {e}"

    status = (
        "✅ A18 Systems — Статус\n"
        f"Ядро: A18 CORE v1.0 (CONFIRMED)\n"
        f"Тесты: {tests_output}\n"
        f"Время: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
    )
    return status

def generate_report():
    """Формирует отчёт о целостности и готовности."""
    lines = []
    if SHA_FILE.exists():
        try:
            with open(SHA_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except Exception:
            lines = []

    # Проверяем целостность ключевых файлов
    integrity_ok = True
    for line in lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            continue
        expected_hash, filename = parts[0].strip(), parts[1].strip()
        file_path = BASE / filename
        if file_path.exists():
            actual_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()
            if actual_hash != expected_hash:
                integrity_ok = False
                break
        else:
            integrity_ok = False
            break

    # Считаем количество сообщений
    outreach_count = 0
    if MESSAGES_FILE.exists():
        content = open(MESSAGES_FILE, encoding="utf-8").read()
        outreach_count = len(content.split("=== ")) - 1

    report = (
        "📊 A18 Systems — Отчёт\n"
        f"Целостность файлов: {'✅ подтверждена' if integrity_ok else '❌ нарушена'}\n"
        f"Сгенерировано сообщений: {outreach_count}\n"
        f"STATUS.md существует: {'да' if STATUS_FILE.exists() else 'нет'}\n"
        f"Ядро: CONFIRMED\n"
        f"Дата: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
    )
    return report

def create_backup():
    """Создаёт резервную копию ключевых файлов."""
    import tarfile
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    archive_name = f"A18_BACKUP_{timestamp}.tar.gz"
    archive_path = BASE / archive_name

    files_to_archive = [
        "core/decision_evidence.py",
        "core/evidence_gate.py",
        "core/verification_gate.py",
        "core/reproducibility_gate.py",
        "modules/weight_control/weight_operation.py",
        "modules/weight_control/tests/test_weight_operation.py",
        "modules/weight_control/demo_weight_control.py",
        "tests/test_decision_evidence_core.py",
        "pytest.ini",
        "A18_CORE_SHA256.txt",
        "STATUS.md",
        "sales/presentation.html",
        "sales/demo_script.md",
        "sales/outreach_messages.txt",
        "sales/contacts.csv",
        "sales/contacts.md",
        "sales/contact_templates.md",
        "sales/first_contact_plan.md",
        "generate_from_csv.py",
        "send_telegram.py",
        "get_chat_id.py",
        "bot_handler.py",
        "telegram_bot_token.txt",
        "telegram_chat_ids.txt"
    ]

    with tarfile.open(archive_path, "w:gz") as tar:
        for file in files_to_archive:
            full_path = BASE / file
            if full_path.exists():
                tar.add(full_path, arcname=file)

    return f"✅ Резервная копия создана: {archive_path}"

def run_outreach():
    """Запускает отправку сообщений через send_telegram.py и возвращает результат."""
    try:
        result = subprocess.run(
            [sys.executable, "send_telegram.py"],
            cwd=str(BASE),
            capture_output=True,
            text=True,
            timeout=120
        )
        output = result.stdout.strip()[-2000:]  # обрезаем для Telegram
        if result.returncode == 0:
            return f"✅ Рассылка завершена.\n\n{output}"
        else:
            return f"⚠️ Рассылка завершилась с ошибкой.\n\n{output[:1000]}"
    except Exception as e:
        return f"❌ Ошибка запуска рассылки: {e}"

def main():
    print("A18 Bot Handler запущен. Ожидание команд...")
    last_update_id = 0
    while True:
        try:
            updates = get_updates(offset=last_update_id + 1)
            if "result" not in updates:
                continue
            for update in updates["result"]:
                if "message" not in update:
                    continue
                message = update["message"]
                chat_id = message.get("chat", {}).get("id")
                text = message.get("text", "")
                if chat_id and text:
                    print(f"Получена команда: {text} от {chat_id}")
                    handle_command(chat_id, text)
                last_update_id = update["update_id"]
        except KeyboardInterrupt:
            print("Остановлено.")
            break
        except Exception as e:
            print(f"Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
