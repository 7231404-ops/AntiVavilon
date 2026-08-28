"""HMAC-SHA256 подпись и проверка канонических артефактов (без внешних библиотек)."""
import os, hashlib, hmac, secrets
from pathlib import Path

KEYS_DIR = Path(__file__).resolve().parent / "keys"
SECRET_KEY_FILE = KEYS_DIR / "secret_key.bin"
# 32 байта для HMAC-SHA256
KEY_LENGTH = 32

def generate_key():
    """Генерирует новый секретный ключ и сохраняет в файл."""
    KEYS_DIR.mkdir(parents=True, exist_ok=True)
    key = secrets.token_bytes(KEY_LENGTH)
    with open(SECRET_KEY_FILE, "wb") as f:
        f.write(key)
    print("✓ HMAC ключ сгенерирован")

def load_key():
    """Загружает секретный ключ, либо генерирует новый."""
    if not SECRET_KEY_FILE.exists():
        generate_key()
    return SECRET_KEY_FILE.read_bytes()

def sign_artifact(file_path: Path) -> str:
    """Подписывает файл и возвращает hex-подпись (HMAC-SHA256)."""
    key = load_key()
    data = file_path.read_bytes()
    sig = hmac.new(key, data, hashlib.sha256).hexdigest()
    return sig

def verify_artifact(file_path: Path, signature_hex: str) -> bool:
    """Проверяет подпись файла. Возвращает True/False."""
    key = load_key()
    data = file_path.read_bytes()
    expected = hmac.new(key, data, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_hex)

def sign_and_save(artifact_path: Path):
    """Подписывает артефакт и сохраняет подпись в .sig файл."""
    if not artifact_path.exists():
        return
    sig_path = artifact_path.with_suffix(artifact_path.suffix + ".sig")
    signature = sign_artifact(artifact_path)
    sig_path.write_text(signature)
    return signature

def verify_from_sig(artifact_path: Path) -> bool:
    """Проверяет артефакт по .sig файлу."""
    sig_path = artifact_path.with_suffix(artifact_path.suffix + ".sig")
    if not sig_path.exists():
        return False
    signature_hex = sig_path.read_text().strip()
    return verify_artifact(artifact_path, signature_hex)
