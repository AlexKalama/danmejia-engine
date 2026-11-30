#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q CHAIN-DONE shorts/picR2.log 2>/dev/null; do sleep 20; done
for n in 9 10 11 12 13 14 15 16; do until [ -f shorts/s$n/phrases.json ] && [ -f shorts/s$n/phrases.ok ]; do sleep 20; done; done
zsh shorts/fix_chain.sh shorts/finR2.log $(for n in $(seq 1 16); do echo "$n:caps,mix,asm"; done)
for n in $(seq 1 16); do zsh shorts/qa.sh $n > shorts/s$n/qa.txt 2>&1; ~/.ai-video-editor/venv/bin/python shorts/qa2.py $n > /dev/null 2>&1; done
echo QA-DONE >> shorts/finR2.log
