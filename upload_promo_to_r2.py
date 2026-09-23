#!/usr/bin/env python3
"""
upload_promo_to_r2.py — загрузка промо-роликов Радио-102 в R2
с автоматическим удалением локальных файлов после успешной загрузки.
"""

import os
import sys
import hashlib
import datetime
import glob
import logging

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

R2_ACCESS_KEY_ID     = os.environ.get("R2_ACCESS_KEY_ID", "")
R2_SECRET_ACCESS_KEY = os.environ.get("R2_SECRET_ACCESS_KEY", "")
R2_ENDPOINT_URL      = "https://c18cca534f3030423060c4dd152ff931.r2.cloudflarestorage.com"
R2_BUCKET_NAME       = "antivavilon-promo"
PROMO_DIR            = os.environ.get("PROMO_DIR", "~/AntiVavilon/outputs")
PROMO_GLOB           = "*.mp4"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("r2-upload")

def get_r2_client():
    return boto3.client(
        "s3",
        endpoint_url=R2_ENDPOINT_URL,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        region_name="auto",
        config=Config(retries={"max_attempts": 3, "mode": "standard"}, max_pool_connections=4),
    )

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def upload_file(s3, local_path: str) -> bool:
    filename = os.path.basename(local_path)
    date_prefix = datetime.date.today().isoformat()
    r2_key = f"promo/{date_prefix}/{filename}"
    file_size = os.path.getsize(local_path)
    local_hash = sha256_file(local_path)
    log.info(f"Загрузка: {filename} ({file_size / 1e6:.1f} MB) → s3://{R2_BUCKET_NAME}/{r2_key}")

    try:
        with open(local_path, "rb") as f:
            s3.put_object(
                Bucket=R2_BUCKET_NAME,
                Key=r2_key,
                Body=f,
                ContentType="video/mp4",
            )
        head = s3.head_object(Bucket=R2_BUCKET_NAME, Key=r2_key)
        if head["ContentLength"] != file_size:
            log.error(f"Размер не совпадает! Локально={file_size}, R2={head['ContentLength']}")
            return False
        log.info(f"✅ Загружено: {r2_key} (SHA256: {local_hash[:16]}...)")
        return True
    except ClientError as e:
        log.error(f"❌ Ошибка загрузки {filename}: {e}")
        return False

def main():
    if not R2_ACCESS_KEY_ID or not R2_SECRET_ACCESS_KEY:
        log.error("Переменные R2_ACCESS_KEY_ID и R2_SECRET_ACCESS_KEY не заданы!")
        return 1
    promo_dir = os.path.expanduser(PROMO_DIR)
    files = sorted(glob.glob(os.path.join(promo_dir, PROMO_GLOB)))
    if not files:
        log.info("Нет .mp4 файлов для загрузки.")
        return 0
    s3 = get_r2_client()
    uploaded, failed = 0, 0
    for filepath in files:
        if upload_file(s3, filepath):
            try:
                os.remove(filepath)
                log.info(f"🗑️ Удалён локальный файл: {filepath}")
            except OSError as e:
                log.warning(f"Не удалось удалить {filepath}: {e}")
            uploaded += 1
        else:
            failed += 1
    log.info(f"Итог: загружено={uploaded}, ошибок={failed}")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
