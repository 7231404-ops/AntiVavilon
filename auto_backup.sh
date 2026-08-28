#!/bin/sh
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
cp ~/AntiVavilon/pipeline.json ~/AntiVavilon/backups/pipeline_${TIMESTAMP}.json 2>/dev/null
cp ~/AntiVavilon/data/finance.db ~/AntiVavilon/backups/finance_${TIMESTAMP}.db 2>/dev/null
