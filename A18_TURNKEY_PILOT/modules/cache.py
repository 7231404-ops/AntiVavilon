"""
Гибридный кеш для аудио (LRU + TTL).
Использует SQLite + файловую систему.
"""

import asyncio
import hashlib
import logging
import os
import sqlite3
import time
from pathlib import Path
from typing import Optional, Dict, Any
import aiosqlite

logger = logging.getLogger(__name__)

# Настройки из переменных окружения (можно через .env или export)
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_MAX_SIZE_GB = float(os.getenv("CACHE_MAX_SIZE_GB", "10"))
CACHE_TTL_DAYS = int(os.getenv("CACHE_TTL_DAYS", "7"))
CACHE_AUDIO_DIR = os.getenv("CACHE_AUDIO_DIR", "./cache/audio")


class CacheManager:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True

        self.enabled = CACHE_ENABLED
        self.max_size_bytes = CACHE_MAX_SIZE_GB * 1024**3
        self.ttl_days = CACHE_TTL_DAYS
        self.base_dir = Path(CACHE_AUDIO_DIR)
        self.meta_db_path = self.base_dir.parent / 'meta.db'

        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.meta_db_path.parent.mkdir(parents=True, exist_ok=True)

        self._init_db_sync()
        self._cleanup_task = None

    def _init_db_sync(self):
        with sqlite3.connect(str(self.meta_db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache_audio (
                    key TEXT PRIMARY KEY,
                    file_path TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    created_at REAL NOT NULL,
                    last_access REAL NOT NULL,
                    access_count INTEGER DEFAULT 0
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_last_access ON cache_audio(last_access)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON cache_audio(created_at)")

    async def get_audio(
        self,
        text: str,
        lang: str,
        voice: str,
        rate: float = 1.0,
        pitch: float = 1.0,
    ) -> Optional[Path]:
        if not self.enabled:
            return None

        key = self._make_key(text, lang, voice, rate, pitch)

        async with aiosqlite.connect(str(self.meta_db_path)) as db:
            cursor = await db.execute(
                "SELECT file_path, last_access, access_count FROM cache_audio WHERE key = ?",
                (key,)
            )
            row = await cursor.fetchone()

        if row:
            file_path = Path(row[0])
            if file_path.exists():
                await self._update_access(key, row[2] + 1)
                logger.debug(f"[CACHE] HIT for key {key[:8]}...")
                return file_path
            else:
                await self._delete_entry(key)
                logger.warning(f"[CACHE] File missing for key {key[:8]}... removed from DB")

        logger.debug(f"[CACHE] MISS for key {key[:8]}...")
        return None

    async def set_audio(
        self,
        text: str,
        lang: str,
        voice: str,
        rate: float,
        pitch: float,
        file_path: Path,
    ) -> None:
        if not self.enabled:
            return

        key = self._make_key(text, lang, voice, rate, pitch)
        size = file_path.stat().st_size
        await self._evict_if_needed(size)

        dest_path = self.base_dir / f"{key}.mp3"
        await asyncio.to_thread(lambda: self._copy_file(file_path, dest_path))

        now = time.time()
        async with aiosqlite.connect(str(self.meta_db_path)) as db:
            await db.execute(
                """
                INSERT OR REPLACE INTO cache_audio (key, file_path, size_bytes, created_at, last_access, access_count)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (key, str(dest_path), size, now, now, 0)
            )
            await db.commit()

        logger.info(f"[CACHE] Stored audio for key {key[:8]}..., size {size/1024:.1f} KB")

    def _make_key(self, text: str, lang: str, voice: str, rate: float, pitch: float) -> str:
        raw = f"{text}|{lang}|{voice}|{rate:.2f}|{pitch:.2f}"
        return hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]

    async def _update_access(self, key: str, new_count: int) -> None:
        async with aiosqlite.connect(str(self.meta_db_path)) as db:
            await db.execute(
                "UPDATE cache_audio SET last_access = ?, access_count = ? WHERE key = ?",
                (time.time(), new_count, key)
            )
            await db.commit()

    async def _delete_entry(self, key: str) -> None:
        async with aiosqlite.connect(str(self.meta_db_path)) as db:
            await db.execute("DELETE FROM cache_audio WHERE key = ?", (key,))
            await db.commit()

    async def _evict_if_needed(self, new_file_size: int) -> None:
        async with aiosqlite.connect(str(self.meta_db_path)) as db:
            cursor = await db.execute("SELECT SUM(size_bytes) FROM cache_audio")
            row = await cursor.fetchone()
            current_size = row[0] or 0

            if current_size + new_file_size <= self.max_size_bytes:
                return

            target_size = self.max_size_bytes - new_file_size - int(self.max_size_bytes * 0.1)
            if target_size < 0:
                target_size = 0

            while True:
                cursor = await db.execute(
                    "SELECT key, size_bytes FROM cache_audio ORDER BY last_access ASC LIMIT 100"
                )
                rows = await cursor.fetchall()
                if not rows:
                    break

                for key, size in rows:
                    file_path = self.base_dir / f"{key}.mp3"
                    await asyncio.to_thread(lambda: self._safe_delete(file_path))
                    await db.execute("DELETE FROM cache_audio WHERE key = ?", (key,))
                    current_size -= size
                    if current_size <= target_size:
                        break
                await db.commit()
                if current_size <= target_size:
                    break

            logger.info(f"[CACHE] Evicted {len(rows)} entries, new total size {current_size/1024**3:.2f} GB")

    @staticmethod
    def _copy_file(src: Path, dst: Path) -> None:
        import shutil
        shutil.copy2(src, dst)

    @staticmethod
    def _safe_delete(path: Path) -> None:
        if path.exists():
            path.unlink()

    async def start_cleanup_task(self, interval_seconds: int = 3600) -> None:
        if self._cleanup_task is not None:
            return
        self._cleanup_task = asyncio.create_task(self._cleanup_loop(interval_seconds))

    async def _cleanup_loop(self, interval: int) -> None:
        while True:
            await asyncio.sleep(interval)
            await self._cleanup_expired()

    async def _cleanup_expired(self) -> None:
        threshold = time.time() - self.ttl_days * 86400
        async with aiosqlite.connect(str(self.meta_db_path)) as db:
            cursor = await db.execute(
                "SELECT key, file_path FROM cache_audio WHERE created_at < ?",
                (threshold,)
            )
            rows = await cursor.fetchall()
            for key, file_path_str in rows:
                path = Path(file_path_str)
                await asyncio.to_thread(lambda: self._safe_delete(path))
                await db.execute("DELETE FROM cache_audio WHERE key = ?", (key,))
            await db.commit()
            if rows:
                logger.info(f"[CACHE] Cleaned up {len(rows)} expired entries")

    async def get_stats(self) -> Dict[str, Any]:
        async with aiosqlite.connect(str(self.meta_db_path)) as db:
            cursor = await db.execute("SELECT COUNT(*), SUM(size_bytes) FROM cache_audio")
            count, total_size = await cursor.fetchone()
            total_size = total_size or 0
        return {
            "enabled": self.enabled,
            "entries": count,
            "total_size_bytes": total_size,
            "max_size_bytes": self.max_size_bytes,
            "ttl_days": self.ttl_days,
        }


_cache_manager = None

def get_cache_manager() -> CacheManager:
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager
