#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q CHAIN-DONE shorts/finL.log 2>/dev/null; do sleep 30; done
zsh shorts/fix_chain.sh shorts/finM.log 4:shots,render,giant,asm 5:shots,render,giant,asm
