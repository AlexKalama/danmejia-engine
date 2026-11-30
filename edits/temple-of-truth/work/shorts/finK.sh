#!/bin/zsh
cd ~/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q CHAIN-DONE shorts/finI.log && grep -q CHAIN-DONE shorts/finJ.log 2>/dev/null; do sleep 30; done
X=(13:asm 7:shots,render,caps,giant,mix,asm)
for n in $(grep FAILED shorts/finI.log | sed -E 's/^S([0-9]+) FAILED.*/\1/' | sort -u); do [[ $n == 7 || $n == 13 ]] || X+=($n:asm); done
zsh shorts/fix_chain.sh shorts/finK.log $X
