#!/bin/bash
# bash stills.sh ИМЯ "t1,t2,…" [колонок] — кадры одним листом build/ИМЯ.jpg
export NODE_PATH=$(npm root -g)
cd "$(dirname "$0")"; rm -rf "build/$1"; STILLS=$2 DATA=build/data.json timeout 115 node ../plane3d/render9.js "${PAGE:-scene.html}" "build/$1" x 100 2>&1 | grep -v "GPU stall" | head -20
montage $(ls build/$1/*.jpg | sort -V) -tile ${3:-6}x -geometry 324x576+3+3 build/$1.jpg
