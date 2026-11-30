#!/usr/bin/env bash
# Clean Dan's voice (CapCut-style "reduce noise + enhance voice"): rumble cut, RNNoise speech denoise, light FFT denoise,
# de-ess, gentle low-mid cut and presence lift, soft compression. Video is copied untouched.
#   bash tools/clean_voice.sh <in.mp4> <out.mp4>
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$ROOT/tools/bin:$HOME/.local/bin:$PATH"
M="$ROOT/library/models/rnnoise-bd.rnnn"
ffmpeg -v error -y -i "$1" -c:v copy -af "highpass=f=70,arnndn=m=$M:mix=0.9,afftdn=nr=6:nf=-45,deesser=i=0.35:f=0.5,equalizer=f=180:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-21dB:ratio=2.6:attack=12:release=140:makeup=3" -c:a aac -b:a 256k -ar 48000 "$2"
