#!/bin/bash
find ~/AntiVavilon/logs/ ~/AntiVavilon/data/ -type f -name "*.log" -size +2M 2>/dev/null | while read -r logfile; do
    tail -n 500 "$logfile" > "${logfile}.tmp" && mv "${logfile}.tmp" "$logfile"
done
