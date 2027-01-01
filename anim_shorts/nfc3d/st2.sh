#!/bin/bash
# bash st2.sh ИМЯ "t1,t2,…" [колонок] — кадры двумя процессами, READY ждём не дольше 40 с; итог build/ИМЯ.jpg
cd "$(dirname "$0")"; bash check.sh || exit 1; export NODE_PATH=$(npm root -g) DATA=build/data.json; O=build/st_$1; mkdir -p $O; IFS=, read -ra A <<< "$2"; n=$(( (${#A[@]} + 1) / 2 ))
j() { local IFS=,; echo "$*"; }
STILLS=$(j "${A[@]:0:n}") timeout 100 node ../plane3d/render9.js "${PAGE:-scene.html}" $O x 100 2>&1 | grep -E "PAGEERR|\[page\]|Error" | head -5 &
[ ${#A[@]} -gt 1 ] && STILLS=$(j "${A[@]:n}") timeout 100 node ../plane3d/render9.js "${PAGE:-scene.html}" $O x 100 2>&1 | grep -E "PAGEERR|\[page\]|Error" | head -5 &
wait; L=""; for t in "${A[@]}"; do f=$O/t$(printf %.2f $t).jpg; [ -s $f ] && L="$L $f"; done
[ -n "$L" ] && montage $L -tile ${3:-6}x -geometry ${G:-324x576}+3+3 build/$1.jpg && ls -la build/$1.jpg
