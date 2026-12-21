#!/bin/bash
# Полный рендер лонга кусками параллельно и склейка: bash render_all.sh [JOBS]
# Куски: build/parts/pNN.mp4 (готовые куски пропускаются — можно перезапускать), итог: build/video.mp4
set -e
cd "$(dirname "$0")"
J=${1:-3}
N=$(python3 -I -c "import json;d=json.load(open('build/data.json'));print(round(d['dur']*d['fps']))")
K=$((J * 4)); STEP=$(((N + K - 1) / K))
mkdir -p build/parts
run_part() {
  i=$1; a=$((i * STEP)); b=$((a + STEP)); f=$(printf "build/parts/p%02d.mp4" "$i")
  [ -s "$f.ok" ] && return 0
  nice -n 8 node render16.js scene.html build/data.json "$f" "$a" "$b" > "build/parts/p$(printf %02d "$i").log" 2>&1 && echo ok > "$f.ok"
}
export -f run_part; export STEP
seq 0 $((K - 1)) | xargs -P "$J" -I{} bash -c 'run_part {}'
ls build/parts/p*.mp4.ok | wc -l | grep -qx "$K" || { echo "не все куски готовы"; exit 1; }
: > build/parts/list.txt
for i in $(seq 0 $((K - 1))); do printf "file 'p%02d.mp4'\n" "$i" >> build/parts/list.txt; done
ffmpeg -y -v error -f concat -safe 0 -i build/parts/list.txt -c copy build/video.mp4
echo "DONE video $(ffprobe -v error -show_entries format=duration -of csv=p=0 build/video.mp4)"
