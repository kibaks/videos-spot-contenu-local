O=../livrables/langues
one(){ lg=$1; name=$2; cut=$3; fmt=$4; mkdir -p "$O/$name/videos"
  SPOT_LANG=$lg node render.js $cut $fmt ${TMPDIR:-/tmp}/mute_${lg}_${cut}_${fmt}.mp4 > ${TMPDIR:-/tmp}/lg_${lg}_${cut}_${fmt}.txt 2>&1
  case $cut in main90) a=audio/m90.wav;; tv30) a=audio/m30.wav;; caps15) a=audio/m15.wav;; esac
  ffmpeg -hide_banner -loglevel error -y -i ${TMPDIR:-/tmp}/mute_${lg}_${cut}_${fmt}.mp4 -i $a -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$O/$name/videos/ARMP_ContenuLocal_${cut}_${fmt}_${lg}.mp4" && rm ${TMPDIR:-/tmp}/mute_${lg}_${cut}_${fmt}.mp4; }
jobs_for(){ lg=$1; name=$2; for c in main90 tv30 caps15; do for f in 16x9 9x16 1x1; do echo "$lg $name $c $f"; done; done; }
export -f one; export O
{ jobs_for ln Lingala; jobs_for sw Swahili; jobs_for lu Tshiluba; jobs_for kg Kikongo; } | xargs -P 3 -L 1 bash -c 'one "$0" "$1" "$2" "$3"'
echo ALLDONE
