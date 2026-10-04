#!/usr/bin/env bash
set -e

OUT_DIR="$HOME/AntiVavilon/media"
mkdir -p "$OUT_DIR"
OUT_FILE="$OUT_DIR/a18_proof_15s.mp4"

echo "🎬 Сборка инженерного промо 9:16 (15 сек, 432 Гц)..."

ffmpeg -y \
  -f lavfi -i "color=c=0x0d1117:s=1080x1920:d=15:r=30" \
  -f lavfi -i "sine=frequency=432:sample_rate=44100:duration=15" \
  -vf "
    drawtext=text='A18 SYSTEMS':fontcolor=white:fontsize=82:x=(w-text_w)/2:y=350,
    drawtext=text='SOVEREIGN EDGE NODE // TCH-20 KOSTANAY':fontcolor=0x58a6ff:fontsize=38:x=(w-text_w)/2:y=480,
    drawtext=text='STAGE: TRL 6 (PRE-REVENUE)':fontcolor=0x3fb950:fontsize=46:x=(w-text_w)/2:y=720,
    drawtext=text='LOCAL AIR-GAP GATEWAY: 127.0.0.1:8088':fontcolor=0xc9d1d9:fontsize=36:x=(w-text_w)/2:y=860,
    drawtext=text='KNOWLEDGE REPO: 10,796 DOCS (FTS5)':fontcolor=0xc9d1d9:fontsize=36:x=(w-text_w)/2:y=940,
    drawtext=text='JURISDICTION: LAW OF RK ON PERSONAL DATA':fontcolor=0xc9d1d9:fontsize=36:x=(w-text_w)/2:y=1020,
    drawtext=text='ROUTE: CLOUDFLARE EDGE (AKX NODE)':fontcolor=0xc9d1d9:fontsize=36:x=(w-text_w)/2:y=1100,
    drawtext=text='OCTOBER 2026 // ASTANA HUB':fontcolor=0xd29922:fontsize=44:x=(w-text_w)/2:y=1400
  " \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest "$OUT_FILE"

echo "✅ Видео успешно сгенерировано: $OUT_FILE"
