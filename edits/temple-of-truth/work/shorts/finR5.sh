#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/work
args=("9:render,giant,caps,mix,asm" "13:render,giant,caps,mix,asm")
for n in 1 2 3 4 5 6 7 8 10 11 12 14 15 16; do args+=("${n}:caps,mix,asm"); done
zsh shorts/fix_chain.sh shorts/finR5.log $args
for n in $(seq 1 16); do zsh shorts/qa.sh $n > shorts/s$n/qa.txt 2>&1; ~/.ai-video-editor/venv/bin/python shorts/qa2.py $n > /dev/null 2>&1; done
echo QA-DONE >> shorts/finR5.log
