#!/usr/bin/env bash

COMMAND=$1

case "$COMMAND" in
    health|status)
        python3 modules/a18_adapters/a18_telemetry.py
        ;;
    check)
        sha256sum -c MULTI_DOMAIN_INTEGRATION_MANIFEST.sha256
        ;;
    restart)
        ./a18_start.sh
        ;;
    test-odoo)
        python3 modules/a18_adapters/a18_odoo_connector.py
        ;;
    *)
        echo "Использование: a18 {health|check|restart|test-odoo}"
        ;;
esac
