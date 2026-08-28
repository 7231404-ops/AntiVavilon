#!/bin/bash
while true; do
    python -c "from a18_os.modules.notifications import run_deadline_check; run_deadline_check()"
    sleep 86400  # 24 часа
done
