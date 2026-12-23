#!/bin/bash
# bash render_all.sh DUR [JOBS] → build/video.mp4 (кусками параллельно)
set -e
export NODE_PATH=$(npm root -g)
cd "$(dirname "$0")"; DUR=$1; J=${2:-3}; N=$(python3 -c "print(round($DUR*30))"); STEP=$(((N + J - 1) / J)); rm -rf build/parts; mkdir -p build/parts
for i in $(seq 0 $((J - 1))); do (F0=$((i * STEP)) F1=$((i * STEP + STEP)) DATA=build/data.json nice -n 8 node ../engine/render.js scene.html build/parts/p$i.mp4 build/words.json "$DUR" > build/parts/p$i.log 2>&1) & done; wait
for i in $(seq 0 $((J - 1))); do echo "file 'p$i.mp4'"; done > build/parts/list.txt
if grep -l "Error" build/parts/p*.log; then echo "FAILED: в части ошибка"; exit 1; fi
ffmpeg -y -v error -f concat -safe 0 -i build/parts/list.txt -c copy build/video.mp4; echo "DONE $(ffprobe -v error -show_entries format=duration -of csv=p=0 build/video.mp4)"
