#!/bin/zsh
# sheet.sh file out.jpg t1 t2 ... : one frame per time, 6 per row
f=$1; o=$2; shift 2; i=0; d=/tmp/claude-501/sh_$$; mkdir -p $d
for t in "$@"; do ffmpeg -v error -y -ss $t -i "$f" -frames:v 1 -vf "scale=270:480,drawtext=text='$t':x=6:y=6:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5" $d/$(printf %03d $i).png; i=$((i+1)); done
ffmpeg -v error -y -pattern_type glob -i "$d/*.png" -vf "tile=6x$(( (i+5)/6 ))" -frames:v 1 "$o"; rm -rf $d
