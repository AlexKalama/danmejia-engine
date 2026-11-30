#!/bin/zsh
# sheet.sh N : contact sheet of the finished Short (one frame every ~2.6 s, 8 columns) -> /tmp/claude-501/s1q/sN.jpg
cd "$(dirname "$0")/.."; export PATH=$HOME/.local/bin:$PATH; f=$(ls shorts/S$1\ -*.mp4 | head -1); mkdir -p /tmp/claude-501/s1q
ffmpeg -v error -i "$f" -vf "fps=1/2.6,scale=216:384,tile=8x4" -frames:v 1 -y /tmp/claude-501/s1q/s$1.jpg
