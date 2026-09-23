#!/bin/bash
# Замените URL на ваш уникальный PING_URL от Healthchecks.io, если используете его
PING_URL="https://hc-ping.com/your-uuid-here"

# Сигнализируем о жизни узла
curl -s -m 10 "$PING_URL" > /dev/null 2>&1 || true
