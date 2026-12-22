#!/usr/bin/env bash
# Spots explicatifs (sans histoire) : 90 s, 30 s, 15 s en 16:9, 9:16 et 1:1, voix clonée (mix_explicatif_<cut>.wav).
set -euo pipefail
cd "$(dirname "$0")"
O=../livrables/videos_explicatifs; mkdir -p $O; T=${TMPDIR:-/tmp}
one(){ cut=$1; fmt=$2
  node render.js $cut $fmt $T/ex_${cut}_${fmt}.mp4 > $T/ex_${cut}_${fmt}.txt 2>&1
  ffmpeg -hide_banner -loglevel error -y -i $T/ex_${cut}_${fmt}.mp4 -i ../livrables/audio/mix_explicatif_${cut}.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $O/ARMP_ContenuLocal_explicatif_${cut}_${fmt}.mp4 && rm $T/ex_${cut}_${fmt}.mp4; }
export -f one; export O T
for c in main90 tv30 caps15; do for f in 16x9 9x16 1x1; do echo "$c $f"; done; done | xargs -P 3 -L 1 bash -c 'one "$0" "$1"'
ls -la $O
