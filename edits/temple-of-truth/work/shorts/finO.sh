#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q CHAIN-DONE shorts/finN.log 2>/dev/null; do sleep 30; done
zsh shorts/fix_chain.sh shorts/finO.log 4:mix,asm 6:mix,asm 13:mix,asm 15:mix,asm
