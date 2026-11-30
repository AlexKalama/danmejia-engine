#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q CHAIN-DONE shorts/finK.log 2>/dev/null; do sleep 30; done
zsh shorts/fix_chain.sh shorts/finL.log 14:shots,render,caps,giant,mix,asm 16:shots,render,caps,giant,mix,asm
