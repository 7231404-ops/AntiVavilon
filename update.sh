#!/data/data/com.termux/files/usr/bin/bash

WORKDIR=$HOME/AntiVavilon
echo "========================================================"
echo "       🔄 AntiVavilon OS // Full System Update          "
echo "========================================================"

cd "$WORKDIR"

# 1. Синхронизация репозитория Git (если настроен remote upstream)
if [ -d ".git" ]; then
  echo "[1/5] Обновление кодовой базы из Git..."
  git pull origin main 2>/dev/null || git pull origin master 2>/dev/null || echo "⚠️ Git pull пропущен (нет апстрима)"
else
  echo "[1/5] Git-репозиторий не инициализирован, пропуск..."
fi

# 2. Синхронизация реестра avpkg и обновление модулей
echo -e "\n[2/5] Синхронизация реестра и проверка пакетов..."
if command -v avpkg >/dev/null 2>&1; then
  avpkg sync
  
  # Проверка и обновление устаревших пакетов
  python3 << 'PYEOF'
import json, os, subprocess

registry_file = os.path.expanduser("~/AntiVavilon/registry.json")
installed_file = os.path.expanduser("~/AntiVavilon/installed.json")

if os.path.exists(registry_file) and os.path.exists(installed_file):
    try:
        with open(registry_file) as f:
            reg = json.load(f).get("packages", {})
        with open(installed_file) as f:
            inst = json.load(f)
            
        for pkg, meta in inst.items():
            if pkg in reg and reg[pkg].get("version") != meta.get("version"):
                print(f"📦 Найдена новая версия для {pkg}: v{reg[pkg]['version']}")
                subprocess.run(["avpkg", "upgrade", pkg])
    except Exception as e:
        print(f"⚠️ Ошибка проверки пакетов: {e}")
PYEOF
else
  echo "⚠️ avpkg не найден в PATH"
fi

# 3. Обновление Python-библиотек
echo -e "\n[3/5] Обновление системных Python-модулей..."
pip install --upgrade aiohttp pyrogram tgcrypto --quiet

# 4. Актуализация прав на исполнение
echo -e "\n[4/5] Восстановление прав на исполняемые файлы..."
chmod +x "$WORKDIR"/*.sh 2>/dev/null || true
chmod +x "$PREFIX"/bin/av "$PREFIX"/bin/avpkg 2>/dev/null || true

# 5. Мягкий перезапуск рабочего контура
echo -e "\n[5/5] Перезапуск стека..."
if [ -x "$WORKDIR/restart.sh" ]; then
  "$WORKDIR/restart.sh"
else
  "$WORKDIR/start_permanent.sh"
fi

echo -e "\n========================================================"
echo "✅ Система AntiVavilon OS успешно обновлена и перезапущена!"
echo "========================================================"
