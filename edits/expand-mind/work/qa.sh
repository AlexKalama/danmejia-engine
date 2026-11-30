#!/bin/zsh
for N in "$@"; do
  F=$(ls $N/N*.mp4 | head -1)
  bf=$(ffmpeg -hide_banner -nostats -i "$F" -vf "blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.002:d=1.2" -an -f null - 2>&1 | grep -cE "black_start|freeze_start")
  ld=$(ffmpeg -hide_banner -nostats -i "$F" -af ebur128=peak=true -vn -f null - 2>&1 | grep -A14 Summary | grep -E "I:|Peak:" | tr -s ' ' | tr '\n' ' ')
  du=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F")
  ffmpeg -v error -y -i "$F" -vf "select='not(mod(n\,90))',scale=216:384,tile=9x3" -frames:v 1 -vsync 0 $N/work/sheet.jpg
  echo "$N | $du s | black/freeze events: $bf | $ld"
done
