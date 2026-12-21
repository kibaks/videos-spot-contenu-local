set -e
O=../livrables/video_muette
run(){ node render.js $1 $2 $O/$1_$2.mp4 > ${TMPDIR:-/tmp}/log_$1_$2.txt 2>&1; }
(run main90 16x9; run tv30 9x16; run caps15 16x9) &
(run main90 9x16; run tv30 16x9) &
(run main90 1x1; run tv30 1x1; run caps15 1x1) &
wait
echo ALLDONE
