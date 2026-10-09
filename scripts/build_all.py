#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Оркестратор сборки витрины Citadel A18.

Сканирует scripts/gen_*.py, запускает каждый генератор в отдельном
процессе с таймаутом 60с, печатает сводку OK/FAIL. В конце прогоняет
gen_index.py для пересборки навигационной страницы docs/index.html.

Exit code 0 — все генераторы отработали, 1 — хотя бы один упал.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(os.path.expanduser("~/AntiVavilon/scripts"))
TIMEOUT = 60

GENERATORS = sorted(
    p for p in SCRIPTS.glob("gen_*.py")
    if p.name != "gen_index.py"
)
INDEX_GEN = SCRIPTS / "gen_index.py"


def run(path: Path):
    t0 = time.time()
    try:
        r = subprocess.run(
            [sys.executable, str(path)],
            capture_output=True, text=True, timeout=TIMEOUT,
        )
        return r.returncode, r.stdout, r.stderr, time.time() - t0
    except subprocess.TimeoutExpired:
        return -1, "", f"TIMEOUT > {TIMEOUT}s", time.time() - t0


def emit(label: str, code: int, out: str, err: str, dt: float):
    mark = "OK  " if code == 0 else "FAIL"
    print(f"[{mark}] {label}  ({dt:.2f}s)")
    for line in (out or "").strip().splitlines():
        print(f"       | {line}")
    if code != 0 and (err or "").strip():
        for line in err.strip().splitlines():
            print(f"       ! {line}")


def main() -> int:
    total = len(GENERATORS) + (1 if INDEX_GEN.exists() else 0)
    print(f"== build_all: {total} шагов ==")
    failed: list[str] = []

    for gen in GENERATORS:
        code, out, err, dt = run(gen)
        emit(gen.name, code, out, err, dt)
        if code != 0:
            failed.append(gen.name)

    if INDEX_GEN.exists():
        code, out, err, dt = run(INDEX_GEN)
        emit(INDEX_GEN.name, code, out, err, dt)
        if code != 0:
            failed.append(INDEX_GEN.name)
    else:
        print(f"[SKIP] {INDEX_GEN.name} отсутствует — витрина не пересобрана")

    print("=" * 52)
    if failed:
        print(f"FAILED: {len(failed)} → {', '.join(failed)}")
        return 1
    print(f"ALL GREEN — {total} шагов отработало")
    return 0


if __name__ == "__main__":
    sys.exit(main())
