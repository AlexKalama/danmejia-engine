#!/bin/zsh
# run_s.sh <N> [stages]  - one Short end to end (log: shorts/sN/build.log)
set -e
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
export PATH=$HOME/.local/bin:$PATH; P=~/.ai-video-editor/venv/bin/python
ST=${2:-shots,render,caps,giant,mix,asm}
$P shorts/sb.py $1 $ST
echo SHORT-$1-DONE
