#!/bin/zsh
# qa.sh N : contact sheet (12 frames), black/freeze scan, loudness -> shorts/sN/qa.txt, shorts/sN/sheet.jpg
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
FF=~/.local/bin/ffmpeg; F=$(ls shorts/S$1\ -\ *.mp4)
D=$(~/.local/bin/ffprobe -v error -show_entries format=duration -of csv=p=0 "$F")
i=0; for f in 0.03 0.08 0.15 0.22 0.3 0.38 0.46 0.55 0.64 0.73 0.82 0.92; do t=$(python3 -c "print($D*$f)"); $FF -v error -y -ss $t -i "$F" -frames:v 1 -vf scale=270:480 shorts/s$1/_q$i.jpg; i=$((i+1)); done
$FF -v error -y $(for i in $(seq 0 11); do echo -n "-i shorts/s$1/_q$i.jpg "; done) -filter_complex "xstack=inputs=12:layout=$(python3 -c "print('|'.join(f'{(i%6)*270}_{(i//6)*480}' for i in range(12)))")" shorts/s$1/sheet.jpg; rm shorts/s$1/_q*.jpg
$FF -hide_banner -nostats -i "$F" -vf "blackdetect=d=0.25:pix_th=0.06,freezedetect=n=0.002:d=1.2" -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|^ +I:|Peak:" > shorts/s$1/qa.txt
echo "dur $D" >> shorts/s$1/qa.txt
