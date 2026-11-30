#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/work
zsh shorts/fix_chain.sh shorts/finR4.log "12:mix,asm" "15:shots,render,giant,caps,mix,asm"
for n in 12 15; do zsh shorts/qa.sh $n > shorts/s$n/qa.txt 2>&1; ~/.ai-video-editor/venv/bin/python shorts/qa2.py $n > /dev/null 2>&1; done
echo QA-DONE >> shorts/finR4.log
