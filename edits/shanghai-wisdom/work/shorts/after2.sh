#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/shanghai-wisdom/work
until grep -q CHAIN-DONE shorts/chainP.log && grep -q CHAIN-DONE shorts/chainQ.log; do sleep 15; done
shorts/chain.sh shorts/chainR.log 3:render,faces,caps,giant,mix,asm 1:caps,asm
