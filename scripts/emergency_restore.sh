#!/data/data/com.termux/files/usr/bin/bash
# A18 SOVEREIGN RESTORE ENGINE: 0+0=1
set -e
BASE="$HOME/AntiVavilon"
mkdir -p "$BASE"
LATEST_ENC=$(ls -t "$BASE/backups"/a18_*.enc 2>/dev/null | head -n 1)

if [ -z "$LATEST_ENC" ]; then
  echo "[!] Ошибка: Зашифрованный архив не найден в $BASE/backups/"
  exit 1
fi

if [ ! -f "$BASE/.control_channel.env" ]; then
  echo "[!] Ошибка: Файл ключа .control_channel.env отсутствует для расшифровки."
  exit 1
fi

echo "[*] Извлечение эталона из: $LATEST_ENC"
TMPDIR=${TMPDIR:-$PREFIX/tmp}
TMP_TAR="$TMPDIR/restore_payload.tar.gz"

openssl enc -d -aes-256-cbc -pbkdf2 -in "$LATEST_ENC" -out "$TMP_TAR" -pass file:"$BASE/.control_channel.env"
cd "$BASE"
tar -xzf "$TMP_TAR"
rm -f "$TMP_TAR"

echo "[✔] Контур восстановлен. Проверка пломбы манифеста..."
python3 -c "from modules.a18_core.verification.evidence_gate import EvidenceGate; print(EvidenceGate().verify({'rule_id':'BOT-30.1'}))"
echo "[✔] Узел готов к запуску watchdog.sh."
