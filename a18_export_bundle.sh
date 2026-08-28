#!/bin/bash
BUNDLE_NAME="A18_Sovereign_Oracle_v0.8_Sealed.tar.gz"
echo "📦 Упаковка запечатанного дистрибутива A18.SYSTEMS..."

# Перерасчет целостности
sha256sum modules/a18_adapters/*.py rules/*.json app.py Dockerfile a18_start.sh a18_watchdog.sh a18_backup.sh > MULTI_DOMAIN_INTEGRATION_MANIFEST.sha256

tar -czf $BUNDLE_NAME modules/ rules/ content/ reports/ app.py Dockerfile a18_start.sh a18_watchdog.sh a18_backup.sh MULTI_DOMAIN_INTEGRATION_MANIFEST.sha256

echo "============================================================"
echo "✅ Архив успешно сформирован: $BUNDLE_NAME"
echo "🔒 SHA-256 Архива: $(sha256sum $BUNDLE_NAME | awk '{print $1}')"
echo "============================================================"
