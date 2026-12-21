#!/usr/bin/env bash
# Montage final de l'histoire de Grâce une fois les clips Wan2.2 copiés dans story/clips/<nom>.mp4
set -euo pipefail
cd "$(dirname "$0")"
python3 prep_clips.py
O=../livrables/videos_histoire; mkdir -p $O; T=${TMPDIR:-/tmp}
for f in 16x9 9x16 1x1; do
  node render.js story90 $f $T/hist_$f.mp4
  ffmpeg -hide_banner -loglevel error -y -i $T/hist_$f.mp4 -i ../livrables/audio/mix_histoire_grace.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O/ARMP_ContenuLocal_histoire_Grace_$f.mp4
done
ls -la $O
