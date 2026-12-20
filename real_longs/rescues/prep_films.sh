#!/bin/bash
# Исходники лонга «7 невероятных спасений» → FILMS (папка films_dir из style.json), по одному файлу на источник.
# Все видео и фото — береговая охрана США, DVIDS (Public Domain). Скачанные файлы лежат в $DL (vid/ и img/).
#   cruise  865516  человек за бортом «Карнивал Вэлор» (тепловизор + камера лебёдки), 720x480 3:2
#   hoefle  875502  спасатель Ричард Хефли о четырёх спасениях (4K → 1080p; новостные врезки 0–38 с НЕ используются)
#   sharks  860114  трое рыбаков и акулы, камера лебёдки, 720x480
#   hawaii  941517  отец и два сына у Ланаи, 640x480
#   ian     859101  ураган «Иэн», камера на шлеме спасателя (GoPro 4:3 внутри 1920x1080 → обрезка 1440x1080)
#   erie    910895  льдина на озере Эри, 1080p
#   cat     941477  моряк и кот, тепловизор, 720x480 3:2
#   alr/alc 884516 / 884892  «Прайватир», Аляска (съёмка с вертолёта / рассказ экипажа), 1080p
#   smash   884516 52.63–54.23 с, замедлено в 2.2 раза (удар судна о скалы)
#   p_*     фото 8721008, 8721003, 8719921 → медленный наезд (photo_clip.py)
set -e
DL=${DL:-/tmp/claude-0/-home-user-Record-muvies/8aa72292-0a31-50de-b1a1-6a44f8aad31c/scratchpad/dv2}
F=$(python3 -c "import json;print(json.load(open('$(dirname "$0")/style.json'))['films_dir'])")
UA="WhatIfLabBot/1.0 (educational video research)"
mkdir -p "$F"
lnk() { [ -e "$F/$2.mp4" ] || ln "$DL/vid/$1.mp4" "$F/$2.mp4" 2>/dev/null || cp "$DL/vid/$1.mp4" "$F/$2.mp4"; }
lnk 865516 cruise; lnk 860114 sharks; lnk 941517 hawaii; lnk 910895 erie; lnk 941477 cat; lnk 884516 alr; lnk 884892 alc
U875=https://d34w7g4gy10iej.cloudfront.net/video/2303/DOD_109493894/DOD_109493894.mp4
U859=https://d34w7g4gy10iej.cloudfront.net/video/2209/DOD_109245646/DOD_109245646.mp4
[ -e "$F/hoefle.mp4" ] || nice ffmpeg -v error -y -user_agent "$UA" -i "$U875" -vf "scale=1920:1080:flags=lanczos" \
  -c:v libx264 -preset veryfast -crf 18 -threads 3 -an "$F/hoefle.mp4"
# ian читается прямо по ссылке (style.json → src_url, pre: crop=1440:1080:240:0)
[ -e "$F/smash.mp4" ] || ffmpeg -v error -y -ss 52.63 -t 1.6 -i "$DL/vid/884516.mp4" \
  -vf "setpts=2.2*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1" -c:v libx264 -crf 15 -an "$F/smash.mp4"
PC=/home/user/Record-muvies/real_shorts/photo_clip.py
[ -e "$F/p_haw_flir.mp4" ] || python3 -I $PC "$DL/img/h8721008.jpg" "$F/p_haw_flir.mp4" 6 --fit 16:9 --from 1.0,0.5,0.5 --to 1.15,0.6,0.62
[ -e "$F/p_haw_crew.mp4" ] || python3 -I $PC "$DL/img/h8721003.jpg" "$F/p_haw_crew.mp4" 7 --fit 4:3 --from 1.0,0.5,0.5 --to 1.08,0.45,0.55
[ -e "$F/p_cat.mp4" ] || python3 -I $PC "$DL/img/cat.jpg" "$F/p_cat.mp4" 8 --fit 4:3 --cy 0.52 --from 1.0,0.5,0.5 --to 1.12,0.4,0.55
ls -la "$F"
