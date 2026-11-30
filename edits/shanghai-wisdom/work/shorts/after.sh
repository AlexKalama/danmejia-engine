#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
until grep -q CHAIN-DONE shorts/chainJ.log; do sleep 15; done
shorts/chain.sh shorts/chainK.log 6:caps,asm 3:caps,asm 1:caps,asm 2:caps,asm 4:caps,asm 5:caps,asm
