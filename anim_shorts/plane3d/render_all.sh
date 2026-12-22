#!/bin/bash
# Рендер шорта кусками параллельно: bash render_all.sh [JOBS] [DUR] → build/video.mp4
set -e
export NODE_PATH=$(npm root -g)
cd "$(dirname "$0")"
J=${1:-3}; DUR=${2:-77.5}; N=$(python3 -c "print(round($DUR*30))"); STEP=$(((N + J - 1) / J))
mkdir -p build/parts
for i in $(seq 0 $((J - 1))); do
  a=$((i * STEP)); b=$((a + STEP)); f=$(printf "build/parts/p%02d.mp4" "$i")
  [ -s "$f.ok" ] && continue
  (F0=$a F1=$b DATA=build/data.json nice -n 8 node render9.js scene.html "$f" build/words.json "$DUR" > "$f.log" 2>&1 && echo ok > "$f.ok") &
done
wait
: > build/parts/list.txt
for i in $(seq 0 $((J - 1))); do printf "file 'p%02d.mp4'\n" "$i" >> build/parts/list.txt; done
ffmpeg -y -v error -f concat -safe 0 -i build/parts/list.txt -c copy build/video.mp4
echo "DONE $(ffprobe -v error -show_entries format=duration -of csv=p=0 build/video.mp4)"
