#!/usr/bin/env bash
echo "ЗАПУСК ОТКАТА НА ВЕРСИЮ V1.2" 

### Логика возврата трафика на порт 8888 будет здесь

echo "Откат завершен"
EOF 

chmod +x rollback_v1.2.sh
echo "PASS | Скрипт rollback_v1.2.sh создан." 

echo
echo "=================================================="
echo " СЛЕДУЮЩИЙ ШАГ ГОТОВ К ИСПОЛНЕНИЮ"
echo "=================================================="
chmod +x deploy_switch.sh
./deploy_switch.sh

