#!/bin/zsh
# run_s.sh <N> [stages]  - one Short end to end (log: shorts/sN/build.log)
set -e
cd "${DAN_WORK:-$(cd "$(dirname "$0")/.." && pwd)}"
export PATH=$HOME/.local/bin:$PATH; P=~/.ai-video-editor/venv/bin/python
ST=${2:-edl,voice,shots,render,caps,giant,mix,asm}
$P shorts/tb.py $1 $ST
echo SHORT-$1-DONE
