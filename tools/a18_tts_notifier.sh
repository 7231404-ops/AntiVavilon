#!/data/data/com.termux/files/usr/bin/bash
# Озвучка новых лидов через RHVoice / termux-tts-speak

TEXT="$1"
if command -v termux-tts-speak >/dev/null 2>&1; then
    termux-tts-speak -l ru -r 1.0 "$TEXT"
fi
