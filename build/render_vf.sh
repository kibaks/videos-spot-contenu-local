O=../livrables/videos_voix_feminine; T=${TMPDIR:-/tmp}
one(){ cut=$1; fmt=$2
  node render.js $cut $fmt $T/vf_mute_${cut}_${fmt}.mp4 > $T/vf_${cut}_${fmt}.txt 2>&1
  ffmpeg -hide_banner -loglevel error -y -i $T/vf_mute_${cut}_${fmt}.mp4 -i ../livrables/audio/mix_voix_feminine_musique_trad_${cut}.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $O/ARMP_ContenuLocal_${cut}_${fmt}_voix_feminine.mp4 && rm $T/vf_mute_${cut}_${fmt}.mp4; }
export -f one; export O T
for c in main90 tv30 caps15; do for f in 16x9 9x16 1x1; do echo "$c $f"; done; done | xargs -P 3 -L 1 bash -c 'one "$0" "$1"'
echo ALLDONE
