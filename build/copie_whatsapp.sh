#!/usr/bin/env bash
# Usage : ./copie_whatsapp.sh video_telephone.mp4 …  → video_telephone_whatsapp.mp4 (720 x 1280)
# copie légère : lisible par les téléphones anciens et rapide à charger
for o in "$@"; do w=${o%.mp4}_whatsapp.mp4; ffmpeg -loglevel error -y -i $o -vf scale=720:1280:flags=lanczos -c:v libx264 -profile:v main -level 3.1 -preset slow -crf 24 -maxrate 1200k -bufsize 2400k -pix_fmt yuv420p -c:a aac -b:a 96k -ar 44100 -movflags +faststart $w; done
