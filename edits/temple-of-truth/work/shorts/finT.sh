#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q "^S7 " shorts/finS.log; do sleep 10; done
pkill -f "fix_chain.sh shorts/finS.log"; sleep 1; pkill -f "shorts/tb.py 8 "; sleep 2
F="edl,voice,shots,render,caps,giant,mix,asm"; A="shots,render,caps,giant,mix,asm"; M="mix,asm"
zsh shorts/fix_chain.sh shorts/finT.log 2:$F 8:$A 6:$M 9:$M 10:$M 11:$A 12:$A 13:$A 14:$A 15:$A 16:$A
