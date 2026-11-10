#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

cd "$HOME/AntiVavilon"

PANEL="$HOME/AntiVavilon/control_panel.sh"
BACKUP="$HOME/AntiVavilon/control_panel.sh.bak_video_factory_20261017_193352"
HELPER="$HOME/AntiVavilon/modules/video_factory/video_factory_menu.sh"
EXPECTED="9e8a02ebc5d52a44280eb2c159569e1fa29fc4585ed3c6d5c99c81020f6bd2ab"

echo "=== 1. Проверка файлов ==="
test -f "$PANEL" || { echo "[STOP] Нет control_panel.sh"; exit 1; }
test -f "$BACKUP" || { echo "[STOP] Нет резервной копии"; exit 1; }
test -f "$HELPER" || { echo "[STOP] Нет video_factory_menu.sh"; exit 1; }
bash -n "$HELPER" || { echo "[STOP] Ошибка синтаксиса помощника"; exit 1; }

echo "=== 2. Безопасное подключение пункта 12 ==="

python3 - <<'PY'
from pathlib import Path
import hashlib
import os
import re
import subprocess
import sys

root = Path.home() / "AntiVavilon"
panel = root / "control_panel.sh"
backup = root / "control_panel.sh.bak_video_factory_20261017_193352"
helper = root / "modules/video_factory/video_factory_menu.sh"

expected_hash = (
    "9e8a02ebc5d52a44280eb2c159569e1fa29fc4585ed3c6d5c99c81020f6bd2ab"
)

original = panel.read_bytes()
backup_bytes = backup.read_bytes()

actual_hash = hashlib.sha256(original).hexdigest()

if actual_hash != expected_hash:
    sys.exit(f"[STOP] Контрольная сумма панели другая: {actual_hash}")

if backup_bytes != original:
    sys.exit("[STOP] Резервная копия отличается от панели")

if not helper.is_file():
    sys.exit("[STOP] Не найден video_factory_menu.sh")

text = original.decode("utf-8")

menu_anchor = 'echo "11. [RAD] Обновить музыку и ротацию радиостанции"\n'
menu_new = menu_anchor + 'echo "12. [VID] Собрать видеопромо"\n'

prompt_old = 'read -p "Выберите действие [0-11]: " act'
prompt_new = 'read -p "Выберите действие [0-12]: " act'

if text.count(menu_anchor) != 1:
    sys.exit("[STOP] Строка пункта 11 в меню не уникальна")

if text.count(prompt_old) != 1:
    sys.exit("[STOP] Строка диапазона выбора не найдена или не уникальна")

case_pattern = re.compile(
    r"(?m)^([ \t]*)11\)\n"
    r"([ \t]*)bash ~/AntiVavilon/radio/update_music\.sh\n"
    r"([ \t]*);;"
)

matches = list(case_pattern.finditer(text))
if len(matches) != 1:
    sys.exit("[STOP] Не удалось однозначно определить обработчик пункта 11")

if '12)\\n' in text:
    sys.exit("[STOP] Похоже, пункт 12 уже существует; автоматическая правка отменена")

text = text.replace(menu_anchor, menu_new, 1)
text = text.replace(prompt_old, prompt_new, 1)

def add_case(match):
    case_indent, command_indent, end_indent = match.groups()
    return (
        f"{case_indent}11)\n"
        f"{command_indent}bash ~/AntiVavilon/radio/update_music.sh\n"
        f"{end_indent};;\n"
        f"{case_indent}12)\n"
        f'{command_indent}bash "$HOME/AntiVavilon/modules/video_factory/video_factory_menu.sh"\n'
        f"{end_indent};;"
    )

text, count = case_pattern.subn(add_case, text, count=1)
if count != 1:
    sys.exit("[STOP] Обработчик пункта 11 не изменён")

updated = text.encode("utf-8")
tmp = panel.with_name("control_panel.sh.video_factory.tmp")

try:
    tmp.write_bytes(updated)
    os.chmod(tmp, panel.stat().st_mode)

    check = subprocess.run(
        ["bash", "-n", str(tmp)],
        capture_output=True,
        text=True
    )
    if check.returncode != 0:
        sys.exit("[STOP] Новая панель не прошла bash -n:\n" + check.stderr)

    # Последняя проверка перед заменой: исходный файл не должен измениться.
    if panel.read_bytes() != original:
        sys.exit("[STOP] Панель изменилась во время установки")

    os.replace(tmp, panel)
finally:
    if tmp.exists():
        tmp.unlink()

print("[PASS] Пункт 12 добавлен")
print("[PASS] Пункты 1–11 сохранены")
print("[PASS] Синтаксис панели проверен")
print("[SHA256]", hashlib.sha256(panel.read_bytes()).hexdigest())
PY

echo
echo "=== 3. Итоговая проверка ==="
bash -n control_panel.sh
grep -n -E '11\. \[RAD\]|12\. \[VID\]|Выберите действие|^[[:space:]]*11\)|^[[:space:]]*12\)' control_panel.sh

echo
echo "=== DIFF: ИСХОДНАЯ ПАНЕЛЬ / НОВАЯ ПАНЕЛЬ ==="
diff -u control_panel.sh.bak_video_factory_20261017_193352 control_panel.sh || true

echo
echo "[DONE] Проверка завершена."
