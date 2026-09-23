#!/data/data/com.termux/files/usr/bin/bash
INDEX=13
for vid in /sdcard/Movies/gemini_generated_video_*.mp4; do
    [ -f "$vid" ] || continue
    NODE_ID=$(printf "%02d" $INDEX)
    cp "$vid" "$HOME/queue/node_${NODE_ID}.mp4"
    printf "УЗЕЛ ${NODE_ID} // НЕЙРОСЕТЬ ГЕНЕРАЦИЯ [A18 MESH]\nСинтезированный узел контура зафиксирован. #AntiVavilon #A18Mesh" > "$HOME/queue/node_${NODE_ID}.txt"
    INDEX=$((INDEX + 1))
done
