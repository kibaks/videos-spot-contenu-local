#!/usr/bin/env bash
# Découpe les clips Wan2.2 (story/clips/*.mp4) en images 25 i/s pour le moteur : story/frames/<nom>/0001.jpg … + count.txt
set -euo pipefail
cd "$(dirname "$0")/story"
for f in clips/*.mp4; do
  n=$(basename "$f" .mp4); d=frames/$n; rm -rf "$d"; mkdir -p "$d"
  ffmpeg -loglevel error -y -i "$f" -vf "fps=25,scale=1920:-2" -q:v 3 "$d/%04d.jpg"
  ls "$d"/*.jpg | wc -l | tr -d ' ' > "$d/count.txt"; echo "$n : $(cat $d/count.txt) images"
done
