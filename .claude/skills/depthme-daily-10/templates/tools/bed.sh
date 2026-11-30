#!/bin/bash
# bed.sh <seconds> <out.wav>: a soft drum-free pad (two detuned sines + filtered noise), placeholder music bed for samples only.
d=$1; o=$2
ffmpeg -v error -y -f lavfi -i "sine=f=110:d=$d" -f lavfi -i "sine=f=164.8:d=$d" -f lavfi -i "sine=f=220.6:d=$d" -f lavfi -i "anoisesrc=d=$d:c=pink:a=0.02" \
 -filter_complex "[0]volume=0.25[a];[1]volume=0.16[b];[2]volume=0.08,tremolo=f=0.15:d=0.6[c];[3]lowpass=f=700[n];[a][b][c][n]amix=inputs=4:normalize=0,afade=t=in:d=1.5,afade=t=out:st=$(echo "$d-2"|bc):d=2,aformat=sample_rates=48000:channel_layouts=stereo" "$o"
