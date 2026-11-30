#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/work
zsh shorts/fix_chain.sh shorts/finR3.log $(for n in $(seq 1 16); do echo "${n}:caps,mix,asm"; done)
for n in $(seq 1 16); do zsh shorts/qa.sh $n > shorts/s$n/qa.txt 2>&1; ~/.ai-video-editor/venv/bin/python shorts/qa2.py $n > /dev/null 2>&1; done
echo QA-DONE >> shorts/finR3.log
