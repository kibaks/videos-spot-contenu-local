#!/usr/bin/env bash
# Rendu et mixage d'un lot (DEST=<dossier> pour un essai à part, sans toucher aux livrables) : ./render_lot.sh "story90 16x9" "main90 9x16" … (3 à la fois, serveur http sur 8765)
set -uo pipefail
cd "$(dirname "$0")"; export T=${TMPDIR:-/tmp}
one(){ c=$1; f=$2
  if [ "$c" = story90 ]; then a=mix_histoire_mputu; o=../livrables/videos_histoire/ARMP_ContenuLocal_histoire_Mputu_$f.mp4; else a=mix_explicatif_$c; o=../livrables/videos_explicatifs/ARMP_ContenuLocal_explicatif_${c}_$f.mp4; fi
  if [ "${SPOT_LANG:-fr}" = ln ]; then a=mix_lingala_$c; o=../livrables/langues/Lingala/videos/ARMP_ContenuLocal_lingala_${c}_$f.mp4; fi   # version lingala (audio : tts/vo_ln.py)
  if [ -n "${SPOT_TEL:-}" ]; then o=../livrables/videos_telephone/$(basename $o _$f.mp4)_telephone.mp4; fi   # version téléphone (tel.css), toujours en 9x16
  if [ -n "${DEST:-}" ]; then o=$DEST/$(basename $o); fi
  node render.js $c $f $T/lot_${SPOT_TEL:+tel_}${SPOT_LANG:-fr}_${c}_$f.mp4 > $T/lot_${SPOT_TEL:+tel_}${SPOT_LANG:-fr}_${c}_$f.txt 2>&1 && ffmpeg -hide_banner -loglevel error -y -i $T/lot_${SPOT_TEL:+tel_}${SPOT_LANG:-fr}_${c}_$f.mp4 -i ../livrables/audio/$a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $o && rm $T/lot_${SPOT_TEL:+tel_}${SPOT_LANG:-fr}_${c}_$f.mp4 && echo "OK $c $f"; }
export -f one; printf '%s\n' "$@" | xargs -P 3 -L 1 bash -c 'one "$0" "$1"'
