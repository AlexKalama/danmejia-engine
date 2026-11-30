#!/bin/zsh
cd /Users/aktorking/Downloads/danmejia-engine/edits/temple-of-truth/work
until grep -q WORDS-DONE shorts/words_all.log; do sleep 15; done
zsh shorts/fix_chain.sh shorts/picR2.log 9:shots,render,giant 12:shots,render,giant 15:shots,render,giant 13:render,giant 7:render,giant 2:render,giant 5:render,giant
