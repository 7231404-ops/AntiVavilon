#!/bin/bash
# Проброс порта 8080 через Cloudflare (генерирует публичный HTTPS URL)
cloudflared tunnel --url http://localhost:8080 > ~/AntiVavilon/tunnel.log 2>&1 &
