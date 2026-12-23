#!/bin/bash
# bash render_all.sh [JOBS] [номера кусков через пробел] → build/video.mp4. Куски по 900 кадров; при повторе можно указать только нужные куски.
export NODE_PATH=$(npm root -g); cd "$(dirname "$0")"; J=${1:-4}; shift; C=900; N=$(python3 -c "import json;print(round(json.load(open('build/data.json'))['dur']*30))"); K=$(((N + C - 1) / C)); mkdir -p build/parts
L="$*"; if [ -z "$L" ]; then L=$(seq 0 $((K - 1))); rm -f build/parts/*; fi
echo $L | tr ' ' '\n' | xargs -P "$J" -I{} bash -c 'a=$(({} * '$C')); timeout 900 nice -n 5 node ../engine/render16.js scene.html build/data.json build/parts/p{}.mp4 $a $((a + '$C')) > build/parts/p{}.log 2>&1'
bad=0; : > build/parts/list.txt; for i in $(seq 0 $((K - 1))); do e=$((i == K - 1 ? N - i * C : C)); n=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 build/parts/p$i.mp4 2>/dev/null); [ "$n" = "$e" ] && ! grep -q "rror\|PAGEERR" build/parts/p$i.log || { echo "кусок $i: $n из $e кадров"; grep -m2 "rror" build/parts/p$i.log; bad=1; }; echo "file 'p$i.mp4'" >> build/parts/list.txt; done
[ $bad = 0 ] || { echo FAILED; exit 1; }
ffmpeg -y -v error -f concat -safe 0 -i build/parts/list.txt -c copy build/video.mp4; echo "DONE $(ffprobe -v error -count_packets -show_entries stream=nb_read_packets,duration -of csv=p=0 build/video.mp4) из $N"
