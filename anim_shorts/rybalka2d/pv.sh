#!/bin/bash
# превʼю: pv.sh [сторінки] → build/s1.jpg, build/s2.jpg
cd "$(dirname "$0")"; NODE_PATH=$(npm root -g) timeout 100 node pages.cjs build/pages $1
for a in 1 2; do montage $(printf "build/pages/%02d.png " $((a*4-3)) $((a*4-2)) $((a*4-1)) $((a*4))) -tile 4x1 -geometry 640x906+6+6 build/s$a.jpg; done
