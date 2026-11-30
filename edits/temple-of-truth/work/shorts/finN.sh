#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q CHAIN-DONE shorts/finM.log 2>/dev/null; do sleep 30; done
zsh shorts/fix_chain.sh shorts/finN.log 9:shots,render,asm
