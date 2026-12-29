#!/bin/bash
# Музыкальная подложка: Григ «Утро» (Musopen Symphony Orchestra, Public Domain), первые 64 с.
# Тихое вступление (флейта и гобой) поднято на 7 дБ, к 44–47 с подъём плавно снимается — кульминация оркестра
# (≈47 с) остаётся в исходной громкости и приходится на спасение 2024 года.
set -e
M=/home/user/Record-muvies/whatif_sun/assets/music/morning_musopen.ogg
cd "$(dirname "$0")"
ffmpeg -v error -y -t 64 -i "$M" \
  -af "volume='if(lt(t,44),2.24,if(lt(t,47),2.24-(t-44)*0.413,1))':eval=frame,aresample=44100,aformat=channel_layouts=stereo" \
  -c:a pcm_s16le build/music_bed.wav
