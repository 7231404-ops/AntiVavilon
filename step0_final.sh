#!/usr/bin/env bash
set -euo pipefail
cd ~/AntiVavilon || { echo "ERROR: ~/AntiVavilon не найден"; exit 1; }

# 1. Создаём каталоги (если ещё не созданы)
mkdir -p core/contracts core/events core/evidence core/verification
mkdir -p adapters services evidence lab
mkdir -p docs/ADR docs/technology-radar
mkdir -p scripts

# 2. Хеш БД до
BEFORE_SHA=$(sha256sum data/mustang_depot.db | awk '{print $1}')
echo "SHA-256 до: $BEFORE_SHA"

# ========== Создание файлов ==========

# ADR-000
cat > docs/ADR/ADR-000-architecture-freeze.md <<'EOF'
# ADR-000: Architecture Freeze & Core Principles

## Статус
Принято

## Дата
2026-08-14

## Контекст
A18 начинает переход от прототипа к системной архитектуре. Необходимо зафиксировать неизменяемое ядро и правила, которые не могут быть нарушены при добавлении новых технологий.

## Решение
Фиксируем следующую последовательность ядра:
