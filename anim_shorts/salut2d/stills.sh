#!/bin/bash
# bash stills.sh ИМЯ "t1,t2,…" [колонок] — кадры одним листом build/ИМЯ.jpg (каждый раз новая папка)
export NODE_PATH=$(npm root -g)
cd "$(dirname "$0")"; O=build/st_$1; mkdir -p build; STILLS=$2 DATA=build/data.json timeout 110 node ../plane3d/render9.js "${PAGE:-scene.html}" "$O" x 100 2>&1 | grep -v "GPU stall" | head -20
L=""; for t in ${2//,/ }; do L="$L $O/t$(printf %.2f $t).jpg"; done
montage $L -tile ${3:-6}x -geometry ${G:-324x576}+3+3 build/$1.jpg
