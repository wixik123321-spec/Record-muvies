#!/bin/bash
# Музыкальная подложка для Лео: Вивальди «Зима» (тревога, падение и спасение) → «Лунный свет» Дебюсси (встреча).
# Обе записи — public domain (Wikimedia Commons). Склейка кроссфейдом 1.5 с на 26.3 с (заканчивается к фразе «А потом — встреча с хозяевами»).
set -e
M=/home/user/Record-muvies/whatif_sun/assets/music
cd "$(dirname "$0")"
ffmpeg -v error -y \
  -ss 54.0 -t 27.78 -i $M/vivaldi_winter_mvt_1_allegro_non_molto_the_usaf_co.mp3 \
  -ss 70.5 -t 19.0 -i $M/clair_de_lune_goedhart.mp3 \
  -filter_complex "[0:a]aresample=44100,aformat=channel_layouts=stereo,volume=7dB[a];[1:a]aresample=44100,aformat=channel_layouts=stereo,volume=-1dB[b];[a][b]acrossfade=d=1.5:c1=tri:c2=tri[m]" \
  -map "[m]" -c:a pcm_s16le build/music_bed.wav
