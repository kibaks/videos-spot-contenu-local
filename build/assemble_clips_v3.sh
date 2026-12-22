#!/usr/bin/env bash
# Assemble les clips agrandis (1920x1056) en clips de scène pour l'histoire de Grâce.
# Usage : ./assemble_clips_v3.sh <dossier_hd> <gare> <sozacom> <ecole>
#   ex. : ./assemble_clips_v3.sh ~/hd gare_vraie_a sozacom_a ecole_a
# Ouverture = Gare centrale puis immeuble Sozacom ; scène de la loi = gros plan radio puis Grâce ;
# fin = Grâce dans une classe équipée de ses pupitres.
set -euo pipefail
cd "$(dirname "$0")"
HD=$1; GARE=$2; SOZ=$3; ECOLE=$4
C=story/clips; I=story/img
X="-c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -an"
xf() { # xf <a> <durée_a> <b> <durée_b> <fondu> <sortie>
  ffmpeg -hide_banner -loglevel error -y -i "$1" -i "$3" -filter_complex \
    "[0:v]trim=0:$2,setpts=PTS-STARTPTS,fps=24[a];[1:v]trim=0:$4,setpts=PTS-STARTPTS,fps=24[b];[a][b]xfade=transition=fade:duration=$5:offset=$(python3 -c "print($2-$5)")[v]" \
    -map "[v]" $X "$6"
}
xf "$HD/$GARE.mp4" 3.6 "$HD/$SOZ.mp4" 4.0 0.6 $C/s01_gare.mp4
xf "$HD/radio.mp4" 4.6 "$HD/s04_radio.mp4" 5.04 0.6 $C/s04_radio.mp4
for n in s02_ouverture s03_atelier s05_formalisation; do ffmpeg -hide_banner -loglevel error -y -i "$HD/$n.mp4" $X $C/$n.mp4; done
ffmpeg -hide_banner -loglevel error -y -i "$HD/$ECOLE.mp4" $X $C/s06_ecole.mp4
# images fixes de repli (première image de chaque clip)
for n in s01_gare s06_ecole; do ffmpeg -hide_banner -loglevel error -y -i $C/$n.mp4 -frames:v 1 $I/$n.png; done
ls -la $C
