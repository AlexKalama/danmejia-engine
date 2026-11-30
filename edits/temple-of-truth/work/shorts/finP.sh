#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q CHAIN-DONE shorts/finO.log 2>/dev/null; do sleep 30; done
zsh shorts/fix_chain.sh shorts/finP.log 13:shots,render,giant,asm
