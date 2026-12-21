set -e
mkdir -p ../livrables/videos
for f in ../livrables/video_muette/*.mp4; do
  b=$(basename $f .mp4); cut=${b%%_*}
  case $cut in main90) a=audio/m90.wav;; tv30) a=audio/m30.wav;; caps15) a=audio/m15.wav;; esac
  ffmpeg -hide_banner -loglevel error -y -i $f -i $a -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart ../livrables/videos/ARMP_ContenuLocal_${b}.mp4
done
ls -la ../livrables/videos
