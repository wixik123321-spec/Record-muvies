#!/bin/bash
# bash stills.sh DATA OUT "t1,t2,…" [cols] — кадры для проверки одним листом
export NODE_PATH=$(npm root -g)
cd "$(dirname "$0")"; rm -rf "build/$2"; STILLS=$3 DATA=$1 timeout 115 node ../engine/render.js "${PAGE:-scene.html}" "build/$2" x 100 2>&1 | grep -v "GPU stall" | head -20
montage $(ls build/$2/*.jpg | sort -V) -tile ${4:-5}x -geometry 432x768+4+4 build/$2.jpg
