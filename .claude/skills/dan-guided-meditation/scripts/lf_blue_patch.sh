#!/bin/zsh
# Long-form only: the words on the cherry-blossom river shot become see-through blue. Re-encodes body frames 9469-9922 (keyframe to keyframe); every other frame and all sound stay the approved ones.
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/awareness
F=~/.local/bin/ffmpeg
K1=9469; K2=9923; A=$((9474-K1)); B=$((9731-K1)); N=$((K2-K1))
G="hue=s=0,curves=all='0/0 0.35/0.22 0.7/0.72 1/1',colorlevels=romin=0.01:romax=0.36:gomin=0.06:gomax=0.62:bomin=0.36:bomax=1.0"
$F -v error -y -ss 315.62 -i body_plain.mp4 -f lavfi -i color=c=black:s=1920x1080:r=30:d=20 -filter_complex_threads 1 -filter_complex "[0:v]setpts=PTS-STARTPTS,format=rgb24,split=3[a][b][c];[b]negate[n1];[c]${G}[n2];[n1][n2]overlay=0:0:format=auto:enable='between(n,${A},${B})',format=rgb24[n];[1:v]setpts=PTS+${K1}/30/TB,ass=words_mask.ass:fontsdir=test/fd,format=gray,setpts=PTS-STARTPTS[m];[n][m]alphamerge[t];[a][t]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -frames:v $N -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -r 30 lf_blue/patch.mp4
cat > lf_blue/body_list.txt <<L
file '../mix/body.mp4'
outpoint $(python3 -c "print(f'{9469/30:.6f}')")
file 'patch.mp4'
file '../mix/body.mp4'
inpoint $(python3 -c "print(f'{9923/30:.6f}')")
L
$F -v error -y -f concat -safe 0 -i lf_blue/body_list.txt -c copy -fflags +genpts lf_blue/body.mp4
printf "file '../mix/montage.mp4'\nfile '../mix/welcome.mp4'\nfile 'body.mp4'\nfile '../mix/end.mp4'\n" > lf_blue/all_list.txt
$F -v error -y -f concat -safe 0 -i lf_blue/all_list.txt -c copy lf_blue/v_all.mp4
$F -v error -y -i lf_blue/v_all.mp4 -i "../../out/2026-11-06/pending/COME-TO-AWARENESS/Come to Awareness Guided Meditation.mp4" -map 0:v -map 1:a -c copy -shortest lf_blue/final.mp4
echo LFDONE
